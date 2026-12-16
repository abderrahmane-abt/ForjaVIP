"""Smart Watch Cache (true timeline coverage, >=85% auto-complete, offline HLS synthesis, local MP4 export) & Slow Wi-Fi Prefetcher."""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
from collections import OrderedDict
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import quote, urljoin, urlparse

from .api import ForjaAPI, SIGNER_URL, append_query, normalize_url_path
from .config import ConfigManager, IMAGE_CACHE_DIR, THUMBS_CACHE_DIR, find_ffmpeg
from .logger import get_logger

logger = get_logger("Forja.StreamCache")

SNRT_ASSET_RE = re.compile(r"/SNRT/(\d+)/", re.IGNORECASE)
HEIGHT_PATH_RE = re.compile(r"(?:/|x)(1080|720|480|360|240|180)p?(?:/|_|$)", re.IGNORECASE)
RES_ATTR_RE = re.compile(r"RESOLUTION=(\d+)x(\d+)", re.IGNORECASE)
URI_ATTR_RE = re.compile(r'URI="([^"]+)"')
NAME_ATTR_RE = re.compile(r'NAME="([^"]+)"')
LANG_ATTR_RE = re.compile(r'LANGUAGE="([^"]+)"')


def _safe_filename(name: str, max_len: int = 120) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", str(name or ""))
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    if not cleaned:
        cleaned = "forja_video"
    if len(cleaned) > max_len:
        cleaned = cleaned[:max_len].rstrip(" .")
    return cleaned


def canonical_url_info(url: str) -> Tuple[str, str, str]:
    """
    Strip expiring BunnyCDN tokens and host variations to produce a stable cache key.
    Returns (asset_id, canonical_path, ext).
    Example: 'https://vod.prod.forja.ma//vod/SNRT/169735/1280x720/s001.ts?token=...'
          -> ('169735', '/vod/SNRT/169735/1280x720/s001.ts', '.ts')
    """
    clean = normalize_url_path(url.split("?", 1)[0])
    parsed = urlparse(clean)
    path = parsed.path or clean
    if not path.startswith("/"):
        path = "/" + path
    m_asset = SNRT_ASSET_RE.search(path)
    asset_id = m_asset.group(1) if m_asset else "misc"
    low = path.lower()
    if low.endswith(".vtt"):
        ext = ".vtt"
    elif low.endswith(".m4s"):
        ext = ".m4s"
    elif low.endswith(".mp4"):
        ext = ".mp4"
    elif low.endswith(".aac"):
        ext = ".aac"
    else:
        ext = ".ts"
    return asset_id, path, ext


def content_type_for_ext(ext: str) -> str:
    ext_l = ext.lower()
    if ext_l == ".vtt":
        return "text/vtt; charset=utf-8"
    if ext_l in (".m4s", ".mp4"):
        return "video/mp4"
    if ext_l == ".aac":
        return "audio/aac"
    return "video/mp2t"


def is_audio_or_sub_path(canonical_path: str) -> bool:
    low = canonical_path.lower()
    return (
        "audio" in low
        or "subtitle" in low
        or "sub_" in low
        or low.endswith(".vtt")
        or low.endswith(".aac")
    )


def guess_height_from_path(canonical_path: str) -> Optional[int]:
    m = HEIGHT_PATH_RE.search(canonical_path)
    if m:
        try:
            return int(m.group(1))
        except ValueError:
            return None
    return None


def parse_master_variants(raw_base: str, master_text: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Parse video and audio variant URIs from a master HLS playlist without network access."""
    clean_base = normalize_url_path(raw_base.split("?", 1)[0])
    video_variants: List[Dict[str, Any]] = []
    audio_variants: List[Dict[str, Any]] = []
    lines = [ln.strip() for ln in (master_text or "").splitlines() if ln.strip()]

    for i, line in enumerate(lines):
        if line.startswith("#EXT-X-MEDIA") and "TYPE=AUDIO" in line.upper():
            m_uri = URI_ATTR_RE.search(line)
            if m_uri:
                abs_u = normalize_url_path(urljoin(clean_base, m_uri.group(1)))
                _, cpath, _ = canonical_url_info(abs_u)
                m_name = NAME_ATTR_RE.search(line)
                m_lang = LANG_ATTR_RE.search(line)
                audio_variants.append(
                    {
                        "uri": abs_u,
                        "cpath": cpath,
                        "name": m_name.group(1) if m_name else "audio",
                        "language": m_lang.group(1) if m_lang else "ar",
                        "default": "DEFAULT=YES" in line.upper(),
                    }
                )
        elif line.startswith("#EXT-X-STREAM-INF"):
            if i + 1 < len(lines) and not lines[i + 1].startswith("#"):
                rel = lines[i + 1]
                abs_u = normalize_url_path(urljoin(clean_base, rel))
                _, cpath, _ = canonical_url_info(abs_u)
                m_res = RES_ATTR_RE.search(line)
                width = int(m_res.group(1)) if m_res else 0
                height = int(m_res.group(2)) if m_res else (guess_height_from_path(cpath) or 0)
                video_variants.append(
                    {
                        "uri": abs_u,
                        "cpath": cpath,
                        "width": width,
                        "height": height,
                    }
                )

    video_variants.sort(key=lambda v: v["height"], reverse=True)
    return video_variants, audio_variants


def parse_media_entries(variant_raw_url: str, m3u8_text: str) -> List[Dict[str, Any]]:
    """Parse ordered segment list (duration, canonical URL, filename) from a variant m3u8."""
    clean_base = normalize_url_path(variant_raw_url.split("?", 1)[0])
    entries: List[Dict[str, Any]] = []
    pending_dur = 8.0
    pending_disc = False

    for raw in (m3u8_text or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#EXT-X-DISCONTINUITY"):
            pending_disc = True
        elif line.startswith("#EXTINF:"):
            try:
                pending_dur = float(line.split(":", 1)[1].split(",", 1)[0].strip())
            except ValueError:
                pending_dur = 8.0
        elif not line.startswith("#"):
            abs_u = normalize_url_path(urljoin(clean_base, line))
            _, cpath, ext = canonical_url_info(abs_u)
            entries.append(
                {
                    "uri": abs_u,
                    "rel": line,
                    "cpath": cpath,
                    "ext": ext,
                    "duration": pending_dur,
                    "discontinuity": pending_disc,
                }
            )
            pending_dur = 8.0
            pending_disc = False
    return entries


class StreamCacheManager:
    """
    Caches watched HLS manifests and individual video/audio/subtitle segments on disk
    using token-free canonical keys so rewatching days or weeks later plays saved parts
    instantly from disk and only pulls unwatched parts from the internet.

    v2.2 additions:
    - True unique-timeline coverage across ABR quality switches (video + shared audio).
    - Rich offline metadata & disk thumbnail caching (+ retroactive backfill for existing cache).
    - Smart >=85% background Auto-Complete (fetches skipped intro/outro & missing audio gaps).
    - Cross-quality offline HLS synthesis with automatic #EXT-X-DISCONTINUITY markers.
    - Instant zero-internet local FFmpeg Export to MP4.
    """

    def __init__(self, api: ForjaAPI, config: ConfigManager, web_mode: bool = False) -> None:
        self.api = api
        self.config = config
        self.web_mode = web_mode
        self._max_bytes_override: Optional[int] = None
        self._lock = threading.RLock()
        self._cache_root: Path = self._configured_root()
        self._total_bytes: int = 0
        self._segment_count: int = 0
        self._videos: Dict[str, Dict[str, Any]] = {}
        self._asset_to_video: Dict[str, str] = {}
        self._variant_heights: Dict[str, int] = {}
        self._non_video_variants: set[str] = set()
        self._dirty = False
        self._last_save = 0.0

        # Coverage cache: video_id -> (ts, coverage_dict)
        self._cov_lock = threading.Lock()
        self._coverage_cache: Dict[str, Tuple[float, Dict[str, Any]]] = {}

        # Slow Wi-Fi RAM ring buffer (used for prefetching even when disk Watch Cache is OFF)
        self._ram_lock = threading.Lock()
        self._ram_cache: "OrderedDict[str, Tuple[bytes, str]]" = OrderedDict()
        self._ram_bytes = 0
        self._ram_max_bytes = 28 * 1024 * 1024  # 28 MB max RAM prefetch cushion

        # Playlist look-ahead registry & request coalescing
        self._pl_lock = threading.Lock()
        self._playlists: "OrderedDict[str, List[str]]" = OrderedDict()
        self._seg_to_pl: Dict[str, Tuple[str, int]] = {}
        self._inflight_lock = threading.Lock()
        self._inflight: Dict[str, threading.Event] = {}
        self._inflight_results: Dict[str, Tuple[Optional[bytes], str, int]] = {}

        # Automatic BunnyCDN token refresh cache per SNRT asset_id
        self._token_lock = threading.Lock()
        self._fresh_tokens: Dict[str, Tuple[float, str]] = {}

        # >=85% Auto-Complete background engine (strictly yields to active playback!)
        self._complete_lock = threading.Lock()
        self._completing: Dict[str, Dict[str, Any]] = {}  # video_id -> progress dict
        self._complete_cooldown: Dict[str, float] = {}  # video_id -> monotonic ts of last failure/check
        self._save_counter_per_vid: Dict[str, int] = {}
        self._event_cb: Optional[Callable[[str, Any], None]] = None

        # Active playback tracking so auto-complete NEVER steals Wi-Fi while watching
        self._playback_lock = threading.Lock()
        self._active_playback: bool = False
        self._last_live_stream_ts: float = 0.0
        self._last_watched_vid: str = ""
        self._idle_event = threading.Event()
        self._idle_event.set()

        self._prefetch_pool = concurrent.futures.ThreadPoolExecutor(
            max_workers=3,
            thread_name_prefix="forja-prefetch",
        )
        self._complete_pool = concurrent.futures.ThreadPoolExecutor(
            max_workers=1,
            thread_name_prefix="forja-autocomplete",
        )
        self._thumb_pool = concurrent.futures.ThreadPoolExecutor(
            max_workers=2,
            thread_name_prefix="forja-cache-thumb",
        )
        self._shutdown = False

        if not self.web_mode:
            self._reload_from_disk()
            # Gently scan existing cached videos after startup for any >=85% intro/outro gaps
            t = threading.Timer(8.0, self._startup_auto_complete_scan)
            t.daemon = True
            t.start()

    def set_event_callback(self, cb: Optional[Callable[[str, Any], None]]) -> None:
        self._event_cb = cb

    def _emit_event(self, event_type: str, payload: Any) -> None:
        cb = self._event_cb
        if cb:
            try:
                cb(event_type, payload)
            except Exception:
                pass

    def set_playback_active(self, active: bool, video_id: str = "") -> None:
        """Called by the Cinema Player when playback starts/stops so auto-complete yields 100% of Wi-Fi."""
        check_vid = ""
        with self._playback_lock:
            self._active_playback = bool(active)
            if video_id and video_id != "trailer":
                self._last_watched_vid = str(video_id)
            if active:
                self._last_live_stream_ts = time.monotonic()
                self._idle_event.clear()
            else:
                self._last_live_stream_ts = 0.0
                self._idle_event.set()
                check_vid = self._last_watched_vid
        logger.debug(f"StreamCache playback_active={active} video={video_id or check_vid}")
        if not active and check_vid and not self._shutdown:
            threading.Thread(
                target=self.maybe_schedule_auto_complete,
                args=(check_vid,),
                name="forja-idle-ac-check",
                daemon=True,
            ).start()

    def note_live_stream_activity(self) -> None:
        """Record a live player segment fetch so auto-complete stays paused during active streaming."""
        with self._playback_lock:
            self._last_live_stream_ts = time.monotonic()

    def is_user_actively_watching(self) -> bool:
        """True while the user has a video playing in Cinema Player or fetched a live segment within 18s."""
        with self._playback_lock:
            if self._active_playback:
                return True
            if self._last_live_stream_ts > 0.0 and (time.monotonic() - self._last_live_stream_ts < 18.0):
                return True
            return False

    def _wait_until_idle(self, video_id: str, reason: str, done_cnt: int, total_missing: int) -> bool:
        """Pause auto-complete with 0 network usage while user is actively watching. Returns False if shutting down."""
        announced_pause = False
        while not self._shutdown and self.is_user_actively_watching():
            if not announced_pause:
                announced_pause = True
                cur_cov = self.inspect_video_coverage(video_id, force=False)
                prog = {
                    "video_id": video_id,
                    "status": "paused_watching",
                    "reason": reason,
                    "done": done_cnt,
                    "total": total_missing,
                    "percent": cur_cov.get("percent", 0),
                }
                with self._complete_lock:
                    if video_id in self._completing:
                        self._completing[video_id] = prog
                logger.info(f"WatchCache auto-complete paused for video={video_id} (yielding bandwidth to active player)")
                self._emit_event("cache_update", {"video_id": video_id, "completing": prog, "stats": self.get_stats()})
            self._idle_event.wait(timeout=1.5)
        return not self._shutdown

    # ------------------------------------------------------------------
    # Directory, Config & Index Management
    # ------------------------------------------------------------------

    def _configured_root(self) -> Path:
        raw = str(self.config.get("stream_cache_dir") or "").strip()
        if not raw:
            raw = str(Path.home() / ".forja-desktop" / "stream_cache")
        return Path(raw).expanduser().resolve()

    def is_enabled(self) -> bool:
        if self.web_mode:
            return False
        return bool(self.config.get("stream_cache_enabled", False))

    def is_slow_wifi_mode(self) -> bool:
        return bool(self.config.get("slow_wifi_mode", False))

    def is_auto_complete_enabled(self) -> bool:
        if self.web_mode:
            return False
        return bool(self.config.get("stream_cache_auto_complete", True))

    def auto_complete_threshold(self) -> int:
        try:
            pct = int(self.config.get("stream_cache_auto_complete_pct", 85) or 85)
        except (ValueError, TypeError):
            pct = 85
        return max(50, min(99, pct))

    def max_bytes(self) -> int:
        if self._max_bytes_override is not None:
            return max(1024, int(self._max_bytes_override))
        try:
            gb = float(self.config.get("stream_cache_max_gb", 10.0) or 10.0)
        except (ValueError, TypeError):
            gb = 10.0
        gb = max(0.5, min(500.0, gb))
        return int(gb * 1024 * 1024 * 1024)

    def policy(self) -> str:
        val = str(self.config.get("stream_cache_policy") or "stop").strip().lower()
        return val if val in ("stop", "auto_evict") else "stop"

    def _invalidate_coverage(self, video_id: Optional[str] = None) -> None:
        with self._cov_lock:
            if video_id is None:
                self._coverage_cache.clear()
            else:
                self._coverage_cache.pop(str(video_id), None)

    def sync_root_if_changed(self) -> None:
        if self.web_mode:
            return
        new_root = self._configured_root()
        with self._lock:
            if new_root != self._cache_root:
                self._save_index_unlocked(force=True)
                self._cache_root = new_root
                self._invalidate_coverage(None)
                self._reload_from_disk()

    def _reload_from_disk(self) -> None:
        with self._lock:
            root = self._cache_root
            self._videos = {}
            self._asset_to_video = {}
            self._total_bytes = 0
            self._segment_count = 0

            if not root.exists():
                return

            idx_path = root / "index.json"
            if idx_path.is_file():
                try:
                    data = json.loads(idx_path.read_text(encoding="utf-8"))
                    if isinstance(data, dict):
                        self._videos = data.get("videos") if isinstance(data.get("videos"), dict) else {}
                        self._asset_to_video = (
                            data.get("asset_to_video") if isinstance(data.get("asset_to_video"), dict) else {}
                        )
                except Exception:
                    pass

            # Always compute exact on-disk size so limits are strictly accurate
            seg_dir = root / "segments"
            man_dir = root / "manifests"
            total = 0
            seg_cnt = 0
            per_asset_bytes: Dict[str, int] = {}
            per_asset_vsegs: Dict[str, int] = {}

            if seg_dir.exists():
                for asset_dir in seg_dir.iterdir():
                    if not asset_dir.is_dir():
                        continue
                    aid = asset_dir.name
                    ab = 0
                    ac = 0
                    for f in asset_dir.iterdir():
                        if f.is_file() and not f.name.endswith(".tmp"):
                            sz = f.stat().st_size
                            ab += sz
                            total += sz
                            seg_cnt += 1
                            if f.name.startswith("v_"):
                                ac += 1
                    per_asset_bytes[aid] = ab
                    per_asset_vsegs[aid] = ac

            if man_dir.exists():
                for f in man_dir.iterdir():
                    if f.is_file() and not f.name.endswith(".tmp"):
                        total += f.stat().st_size

            # Reconcile video entries with real disk totals
            for vid, meta in list(self._videos.items()):
                aid = str(meta.get("asset_id") or "")
                if aid in per_asset_bytes:
                    meta["cached_bytes"] = per_asset_bytes[aid]
                    meta["cached_video_segs"] = per_asset_vsegs.get(aid, meta.get("cached_video_segs", 0))
                elif aid:
                    meta["cached_bytes"] = 0
                    meta["cached_video_segs"] = 0

            self._total_bytes = total
            self._segment_count = seg_cnt
            logger.info(
                f"StreamCache loaded at {root}: {seg_cnt} segments, "
                f"{total / (1024 * 1024):.1f} MB / {self.max_bytes() / (1024**3):.1f} GB"
            )

    def _save_index_unlocked(self, force: bool = False) -> None:
        now = time.monotonic()
        if not force and (not self._dirty or now - self._last_save < 4.0):
            return
        try:
            self._cache_root.mkdir(parents=True, exist_ok=True)
            idx_path = self._cache_root / "index.json"
            tmp = idx_path.with_suffix(".json.tmp")
            payload = {
                "total_bytes": self._total_bytes,
                "segment_count": self._segment_count,
                "videos": self._videos,
                "asset_to_video": self._asset_to_video,
            }
            tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, idx_path)
            self._dirty = False
            self._last_save = now
        except Exception as exc:
            logger.warning(f"StreamCache index save failed: {exc}")

    def _segment_path(self, canonical_path: str, force_non_video: Optional[bool] = None) -> Path:
        asset_id, clean_path, ext = canonical_url_info(canonical_path)
        digest = hashlib.sha1(clean_path.encode("utf-8")).hexdigest()[:24]
        is_nv = is_audio_or_sub_path(clean_path) if force_non_video is None else force_non_video
        prefix = "a_" if is_nv else "v_"
        return self._cache_root / "segments" / asset_id / f"{prefix}{digest}{ext}"

    def _find_existing_segment_path(self, canonical_path: str) -> Optional[Path]:
        """Locate cached segment on disk regardless of whether saved with v_ or a_ prefix."""
        asset_id, clean_path, ext = canonical_url_info(canonical_path)
        digest = hashlib.sha1(clean_path.encode("utf-8")).hexdigest()[:24]
        base_dir = self._cache_root / "segments" / asset_id
        pref_first = "a_" if is_audio_or_sub_path(clean_path) else "v_"
        pref_alt = "v_" if pref_first == "a_" else "a_"
        for pref in (pref_first, pref_alt):
            p = base_dir / f"{pref}{digest}{ext}"
            if p.is_file() and p.stat().st_size > 0:
                return p
        return None

    def _manifest_master_path(self, video_id: str) -> Path:
        safe_id = re.sub(r"[^a-zA-Z0-9_-]", "_", str(video_id))
        return self._cache_root / "manifests" / f"master_{safe_id}.json"

    def _manifest_variant_path(self, canonical_variant_path: str) -> Path:
        digest = hashlib.sha1(canonical_variant_path.encode("utf-8")).hexdigest()[:24]
        return self._cache_root / "manifests" / f"var_{digest}.m3u8"

    # ------------------------------------------------------------------
    # Rich Metadata & Offline Thumbnail Caching
    # ------------------------------------------------------------------

    def _cache_remote_thumb_bg(self, thumb_url: str) -> None:
        if self.web_mode or not thumb_url or not thumb_url.startswith(("http://", "https://")):
            return
        url_hash = hashlib.sha1(thumb_url.encode("utf-8")).hexdigest()[:24]
        low = thumb_url.lower().split("?", 1)[0]
        ext = ".png" if low.endswith(".png") else (".webp" if low.endswith(".webp") else ".jpg")
        cached = IMAGE_CACHE_DIR / f"{url_hash}{ext}"
        if cached.is_file() and cached.stat().st_size > 0:
            return

        def _fetch() -> None:
            if self._shutdown:
                return
            try:
                resp = self.api.session.get(thumb_url, timeout=(6, 12))
                if resp.status_code == 200 and resp.content:
                    IMAGE_CACHE_DIR.mkdir(parents=True, exist_ok=True)
                    tmp = cached.with_suffix(ext + ".tmp")
                    tmp.write_bytes(resp.content)
                    os.replace(tmp, cached)
            except Exception:
                pass

        try:
            self._thumb_pool.submit(_fetch)
        except RuntimeError:
            pass

    def update_video_metadata(self, video_id: str, meta: Dict[str, Any], create: bool = True) -> None:
        """Persist human-readable title, show, season/episode, and thumb for offline display."""
        if self.web_mode or not video_id or str(video_id) == "trailer":
            return
        self.sync_root_if_changed()
        vid = str(video_id)
        thumb_to_fetch = ""
        with self._lock:
            entry = self._videos.get(vid)
            if entry is None:
                if not create:
                    return
                entry = {
                    "video_id": vid,
                    "asset_id": "",
                    "cached_video_segs": 0,
                    "total_video_segs": 0,
                    "cached_bytes": 0,
                    "preferred_height": 0,
                    "height_counts": {},
                    "last_accessed": time.time(),
                }
                self._videos[vid] = entry

            for key in (
                "title",
                "show_name",
                "slug",
                "thumb",
                "year",
                "stream_url",
            ):
                val = meta.get(key)
                if isinstance(val, str) and val.strip():
                    entry[key] = val.strip()
            for int_key in ("season_number", "episode_number", "duration"):
                val = meta.get(int_key)
                if val is not None and str(val).strip() != "":
                    try:
                        iv = int(val)
                        if iv > 0:
                            entry[int_key] = iv
                    except (ValueError, TypeError):
                        pass
            if "is_series" in meta and meta["is_series"] is not None:
                entry["is_series"] = bool(meta["is_series"])
            entry["last_accessed"] = max(float(entry.get("last_accessed") or 0), time.time())
            thumb_to_fetch = str(entry.get("thumb") or "")
            self._dirty = True
            self._save_index_unlocked(force=False)

        if thumb_to_fetch:
            self._cache_remote_thumb_bg(thumb_to_fetch)

    def backfill_from_content_detail(self, detail: Dict[str, Any]) -> int:
        """
        Automatically enrich any ALREADY-cached episodes/movies belonging to this show
        so existing Watch Cache items immediately gain real Arabic/French titles and thumbnails.
        """
        if self.web_mode or not isinstance(detail, dict):
            return 0
        self.sync_root_if_changed()
        show_name = str(detail.get("name") or "").strip()
        slug = str(detail.get("slug") or "").strip()
        year = str(detail.get("year") or "").strip()
        show_thumb = str(detail.get("backdrop") or detail.get("thumb") or detail.get("poster") or "").strip()
        updated = 0

        with self._lock:
            existing_ids = set(self._videos.keys())
        if not existing_ids:
            return 0

        movie = detail.get("movie")
        if isinstance(movie, dict) and str(movie.get("id") or "") in existing_ids:
            self.update_video_metadata(
                str(movie["id"]),
                {
                    "title": show_name,
                    "show_name": "",
                    "slug": slug,
                    "thumb": show_thumb,
                    "year": year,
                    "duration": detail.get("duration") or 0,
                    "is_series": False,
                    "stream_url": movie.get("stream_url") or "",
                },
                create=False,
            )
            updated += 1

        for season in detail.get("seasons") or []:
            s_num = int(season.get("season_number") or 1)
            for ep in season.get("episodes") or []:
                eid = str(ep.get("id") or "")
                if eid in existing_ids:
                    self.update_video_metadata(
                        eid,
                        {
                            "title": str(ep.get("name") or "").strip() or f"Episode {ep.get('episode_number') or ''}",
                            "show_name": show_name,
                            "season_number": int(ep.get("season_number") or s_num),
                            "episode_number": int(ep.get("episode_number") or 0),
                            "slug": slug,
                            "thumb": str(ep.get("thumb") or show_thumb),
                            "year": year,
                            "duration": ep.get("duration") or 0,
                            "is_series": True,
                            "stream_url": ep.get("stream_url") or "",
                        },
                        create=False,
                    )
                    updated += 1

        if updated:
            with self._lock:
                self._save_index_unlocked(force=True)
            logger.info(f"Backfilled offline metadata for {updated} cached video(s) from '{show_name}'")
        return updated

    def get_video_thumb_path(self, video_id: str) -> Optional[Path]:
        """Return a locally cached thumbnail (poster/ep thumb or FFmpeg frame extracted from cached .ts)."""
        if self.web_mode:
            return None
        self.sync_root_if_changed()
        vid = str(video_id)
        with self._lock:
            meta = dict(self._videos.get(vid) or {})

        # 1. Check IMAGE_CACHE_DIR for saved remote episode thumbnail
        thumb_url = str(meta.get("thumb") or "")
        if thumb_url and thumb_url.startswith(("http://", "https://")):
            url_hash = hashlib.sha1(thumb_url.encode("utf-8")).hexdigest()[:24]
            for ext in (".jpg", ".png", ".webp"):
                p = IMAGE_CACHE_DIR / f"{url_hash}{ext}"
                if p.is_file() and p.stat().st_size > 0:
                    return p

        # 2. Check FFmpeg-extracted local frame cache
        THUMBS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        local_frame = THUMBS_CACHE_DIR / f"streamcache_{re.sub(r'[^a-zA-Z0-9_-]', '_', vid)}.jpg"
        if local_frame.is_file() and local_frame.stat().st_size > 0:
            return local_frame

        # 3. Extract a crisp frame from one of the cached video .ts segments (100% offline!)
        asset_id = str(meta.get("asset_id") or "")
        if not asset_id:
            return None
        seg_dir = self._cache_root / "segments" / asset_id
        if not seg_dir.exists():
            return None
        video_files = sorted(
            [f for f in seg_dir.iterdir() if f.is_file() and f.name.startswith("v_") and f.stat().st_size > 16384],
            key=lambda f: f.stat().st_size,
            reverse=True,
        )
        if not video_files:
            return None
        sample_ts = video_files[min(2, len(video_files) - 1)]
        ffmpeg_bin = find_ffmpeg()
        if not ffmpeg_bin:
            return None
        try:
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            proc = subprocess.run(
                [
                    ffmpeg_bin,
                    "-y",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-i",
                    str(sample_ts),
                    "-vframes",
                    "1",
                    "-vf",
                    "scale=480:-1",
                    "-q:v",
                    "4",
                    str(local_frame),
                ],
                capture_output=True,
                timeout=8,
                creationflags=creationflags,
            )
            if proc.returncode == 0 and local_frame.is_file() and local_frame.stat().st_size > 0:
                return local_frame
        except Exception:
            pass
        return None

    # ------------------------------------------------------------------
    # Manifest Caching & True Timeline Coverage Inspection
    # ------------------------------------------------------------------

    def register_master(
        self,
        video_id: str,
        raw_base: str,
        master_text: str,
        variants: List[Dict[str, Any]],
        audio_tracks: Optional[List[Dict[str, Any]]] = None,
        subtitle_tracks: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """Record SNRT asset mapping, variant heights, and persist master playlist if enabled."""
        self.sync_root_if_changed()
        asset_id, _, _ = canonical_url_info(raw_base)
        with self._lock:
            vid = str(video_id)
            if not vid or vid == "trailer":
                vid = asset_id if asset_id != "misc" else "trailer"
            self._asset_to_video[asset_id] = vid
            entry = self._videos.setdefault(
                vid,
                {
                    "video_id": vid,
                    "asset_id": asset_id,
                    "cached_video_segs": 0,
                    "total_video_segs": 0,
                    "cached_bytes": 0,
                    "preferred_height": 0,
                    "height_counts": {},
                    "last_accessed": time.time(),
                },
            )
            entry["asset_id"] = asset_id
            entry["last_accessed"] = time.time()
            if not isinstance(entry.get("height_counts"), dict):
                entry["height_counts"] = {}

            for v in variants or []:
                uri = v.get("uri") or ""
                h = int(v.get("height") or 0)
                if uri and h > 0:
                    _, cpath, _ = canonical_url_info(uri)
                    self._variant_heights[cpath] = h
            for track in (audio_tracks or []) + (subtitle_tracks or []):
                uri = track.get("uri") or ""
                if uri:
                    _, cpath, _ = canonical_url_info(uri)
                    self._non_video_variants.add(cpath)
            self._dirty = True

            if self.is_enabled() and self._total_bytes < self.max_bytes():
                try:
                    mpath = self._manifest_master_path(vid)
                    mpath.parent.mkdir(parents=True, exist_ok=True)
                    tmp = mpath.with_suffix(".json.tmp")
                    data = json.dumps(
                        {"raw_base": raw_base, "master_text": master_text, "asset_id": asset_id},
                        ensure_ascii=False,
                    ).encode("utf-8")
                    old_sz = mpath.stat().st_size if mpath.is_file() else 0
                    tmp.write_bytes(data)
                    os.replace(tmp, mpath)
                    self._total_bytes = max(0, self._total_bytes - old_sz + len(data))
                except Exception as exc:
                    logger.warning(f"Failed caching master manifest for {vid}: {exc}")
            self._save_index_unlocked(force=False)
        self._invalidate_coverage(vid)

    def get_cached_master(self, video_id: str) -> Optional[Dict[str, Any]]:
        if self.web_mode:
            return None
        self.sync_root_if_changed()
        mpath = self._manifest_master_path(str(video_id))
        if not mpath.is_file():
            return None
        try:
            return json.loads(mpath.read_text(encoding="utf-8"))
        except Exception:
            return None

    def register_variant_playlist(
        self,
        variant_url: str,
        raw_playlist_text: str,
        signed_segment_urls: List[str],
    ) -> None:
        """Register segment order for look-ahead prefetching and cache variant playlist if enabled."""
        self.sync_root_if_changed()
        asset_id, c_var_path, _ = canonical_url_info(variant_url)

        with self._pl_lock:
            self._playlists[c_var_path] = list(signed_segment_urls)
            self._playlists.move_to_end(c_var_path)
            while len(self._playlists) > 16:
                self._playlists.popitem(last=False)
            for idx, surl in enumerate(signed_segment_urls):
                _, c_seg, _ = canonical_url_info(surl)
                self._seg_to_pl[c_seg] = (c_var_path, idx)
            if len(self._seg_to_pl) > 8000:
                self._seg_to_pl.clear()
                for pk, urls in self._playlists.items():
                    for idx, surl in enumerate(urls):
                        _, c_seg, _ = canonical_url_info(surl)
                        self._seg_to_pl[c_seg] = (pk, idx)

        is_non_video = is_audio_or_sub_path(c_var_path) or (c_var_path in self._non_video_variants)

        vid_hit: Optional[str] = None
        with self._lock:
            vid = self._asset_to_video.get(asset_id)
            vid_hit = vid
            if vid and vid in self._videos and not is_non_video:
                if signed_segment_urls:
                    self._videos[vid]["total_video_segs"] = len(signed_segment_urls)
                self._dirty = True

            if self.is_enabled() and self._total_bytes < self.max_bytes():
                try:
                    vpath = self._manifest_variant_path(c_var_path)
                    vpath.parent.mkdir(parents=True, exist_ok=True)
                    tmp = vpath.with_suffix(".m3u8.tmp")
                    data = raw_playlist_text.encode("utf-8")
                    old_sz = vpath.stat().st_size if vpath.is_file() else 0
                    tmp.write_bytes(data)
                    os.replace(tmp, vpath)
                    self._total_bytes = max(0, self._total_bytes - old_sz + len(data))
                except Exception:
                    pass
            self._save_index_unlocked(force=False)
        if vid_hit:
            self._invalidate_coverage(vid_hit)

    def get_cached_variant(self, variant_url: str) -> Optional[str]:
        if self.web_mode:
            return None
        self.sync_root_if_changed()
        _, c_var_path, _ = canonical_url_info(variant_url)
        vpath = self._manifest_variant_path(c_var_path)
        if not vpath.is_file():
            return None
        try:
            return vpath.read_text(encoding="utf-8")
        except Exception:
            return None

    def inspect_video_coverage(self, video_id: str, force: bool = False) -> Dict[str, Any]:
        """
        Compute exact unique-timeline slot coverage across all cached ABR resolutions
        AND the shared audio track directly from disk manifests.
        """
        vid = str(video_id)
        now = time.monotonic()
        if not force:
            with self._cov_lock:
                cached_cov = self._coverage_cache.get(vid)
                if cached_cov and (now - cached_cov[0] < 3.0):
                    return cached_cov[1]

        with self._lock:
            meta = dict(self._videos.get(vid) or {})

        default_res: Dict[str, Any] = {
            "video_id": vid,
            "asset_id": str(meta.get("asset_id") or ""),
            "total_video_segs": int(meta.get("total_video_segs") or 0),
            "covered_video_segs": 0,
            "missing_video_indices": [],
            "audio_total": 0,
            "audio_cached": 0,
            "missing_audio_indices": [],
            "per_height_present": {},
            "best_single_height": int(meta.get("preferred_height") or 0),
            "uniform_complete_height": 0,
            "playable_height": int(meta.get("preferred_height") or 0),
            "video_percent": 0,
            "audio_percent": 100,
            "percent": 0,
            "offline_complete": False,
            "offline_ready": False,
            "has_master": False,
            "video_variants": [],
            "audio_variant": None,
            "slot_plan": [],  # per-slot chosen cached entry or None
            "audio_entries": [],
        }

        if self.web_mode:
            return default_res

        master = self.get_cached_master(vid)
        if not master:
            # Fallback to legacy index counts if master manifest wasn't cached
            c_segs = int(meta.get("cached_video_segs") or 0)
            t_segs = int(meta.get("total_video_segs") or 0)
            pct = min(100, int(round((c_segs / t_segs) * 100))) if (t_segs > 0 and c_segs > 0) else 0
            default_res["covered_video_segs"] = min(c_segs, t_segs) if t_segs > 0 else c_segs
            default_res["video_percent"] = pct
            default_res["percent"] = pct
            return default_res

        raw_base = str(master.get("raw_base") or "")
        master_text = str(master.get("master_text") or "")
        default_res["has_master"] = True

        # Handle direct media playlist masters (no #EXT-X-STREAM-INF)
        if "#EXTINF:" in master_text and "#EXT-X-STREAM-INF:" not in master_text:
            v_entries = parse_media_entries(raw_base, master_text)
            total_v = len(v_entries)
            covered = 0
            missing_v: List[int] = []
            slot_plan: List[Optional[Dict[str, Any]]] = []
            h_guess = guess_height_from_path(raw_base) or int(meta.get("preferred_height") or 0)
            for idx, ent in enumerate(v_entries):
                p = self._find_existing_segment_path(ent["cpath"])
                if p is not None:
                    covered += 1
                    slot_plan.append({**ent, "height": h_guess, "disk_path": str(p)})
                else:
                    missing_v.append(idx)
                    slot_plan.append(None)
            vpct = int(round((covered / total_v) * 100)) if total_v > 0 else 0
            res = {
                **default_res,
                "total_video_segs": total_v,
                "covered_video_segs": covered,
                "missing_video_indices": missing_v,
                "per_height_present": {h_guess: covered} if h_guess else {},
                "best_single_height": h_guess,
                "uniform_complete_height": h_guess if (total_v > 0 and covered >= total_v) else 0,
                "playable_height": h_guess,
                "video_percent": vpct,
                "percent": vpct,
                "offline_complete": total_v > 0 and covered >= total_v,
                "offline_ready": covered > 0,
                "slot_plan": slot_plan,
            }
            with self._cov_lock:
                self._coverage_cache[vid] = (now, res)
            return res

        v_vars, a_vars = parse_master_variants(raw_base, master_text)
        default_res["video_variants"] = v_vars

        # Parse all cached video variant playlists; use any cached variant as reference template
        variant_entries_by_h: Dict[int, List[Dict[str, Any]]] = {}
        ref_entries: List[Dict[str, Any]] = []
        for vv in v_vars:
            v_text = self.get_cached_variant(vv["uri"])
            if v_text:
                ents = parse_media_entries(vv["uri"], v_text)
                if ents:
                    variant_entries_by_h[vv["height"]] = ents
                    if len(ents) > len(ref_entries):
                        ref_entries = ents

        # Synthesize sibling entries for variants whose m3u8 wasn't cached yet (identical s000.ts names)
        if ref_entries:
            for vv in v_vars:
                if vv["height"] not in variant_entries_by_h:
                    v_base = normalize_url_path(vv["uri"].split("?", 1)[0])
                    synth: List[Dict[str, Any]] = []
                    for ent in ref_entries:
                        abs_u = normalize_url_path(urljoin(v_base, ent["rel"]))
                        _, cpath, ext = canonical_url_info(abs_u)
                        synth.append(
                            {
                                "uri": abs_u,
                                "rel": ent["rel"],
                                "cpath": cpath,
                                "ext": ext,
                                "duration": ent["duration"],
                                "discontinuity": ent["discontinuity"],
                            }
                        )
                    variant_entries_by_h[vv["height"]] = synth

        total_v = len(ref_entries) or int(meta.get("total_video_segs") or 0)
        sorted_heights = sorted(variant_entries_by_h.keys(), reverse=True)
        per_height_present: Dict[int, int] = {h: 0 for h in sorted_heights}

        # Check every timeline slot 0..total_v-1 across all heights
        slot_candidates: List[List[Dict[str, Any]]] = []
        for idx in range(total_v):
            found_for_slot: List[Dict[str, Any]] = []
            for h in sorted_heights:
                ents = variant_entries_by_h[h]
                if idx < len(ents):
                    ent = ents[idx]
                    p = self._find_existing_segment_path(ent["cpath"])
                    if p is not None:
                        per_height_present[h] += 1
                        found_for_slot.append({**ent, "height": h, "disk_path": str(p)})
            slot_candidates.append(found_for_slot)

        # Determine uniform complete height (highest resolution with 100% of slots)
        uniform_h = 0
        for h in sorted_heights:
            if total_v > 0 and per_height_present.get(h, 0) >= total_v:
                uniform_h = h
                break

        best_single_h = 0
        best_single_cnt = -1
        for h in sorted_heights:
            cnt = per_height_present.get(h, 0)
            if cnt > best_single_cnt:
                best_single_cnt = cnt
                best_single_h = h

        # Build optimal offline playback slot plan:
        # - If one resolution is 100% complete -> use it uniformly (zero resolution changes!)
        # - Else prefer highest cached quality per slot (gives sharpest image from saved parts!)
        covered_v = 0
        missing_v = []
        slot_plan = []
        for idx, cands in enumerate(slot_candidates):
            if not cands:
                missing_v.append(idx)
                slot_plan.append(None)
            else:
                covered_v += 1
                chosen = None
                if uniform_h:
                    chosen = next((c for c in cands if c["height"] == uniform_h), None)
                if chosen is None:
                    chosen = cands[0]  # already ordered highest -> lowest resolution
                slot_plan.append(chosen)

        # Check default audio track coverage
        audio_var = None
        if a_vars:
            audio_var = next((a for a in a_vars if a.get("default")), a_vars[0])
        audio_entries: List[Dict[str, Any]] = []
        audio_total = 0
        audio_cached = 0
        missing_a: List[int] = []
        if audio_var:
            a_text = self.get_cached_variant(audio_var["uri"])
            if a_text:
                audio_entries = parse_media_entries(audio_var["uri"], a_text)
                audio_total = len(audio_entries)
                for idx, ent in enumerate(audio_entries):
                    p = self._find_existing_segment_path(ent["cpath"])
                    if p is not None:
                        audio_cached += 1
                        ent["disk_path"] = str(p)
                    else:
                        ent["disk_path"] = None
                        missing_a.append(idx)
            elif total_v > 0:
                # Audio variant m3u8 not yet cached; treat audio as incomplete if master declared one
                audio_total = total_v
                missing_a = list(range(total_v))

        vpct = min(100, int(round((covered_v / total_v) * 100))) if total_v > 0 else 0
        apct = min(100, int(round((audio_cached / audio_total) * 100))) if audio_total > 0 else 100
        if total_v > 0:
            if audio_total > 0:
                combined_pct = int(round(((covered_v + audio_cached) / (total_v + audio_total)) * 100))
                # Never report 100% if any video or audio segment is still missing!
                if covered_v < total_v or audio_cached < audio_total:
                    combined_pct = min(99, combined_pct)
            else:
                combined_pct = 99 if covered_v < total_v and vpct == 100 else vpct
        else:
            combined_pct = 0

        offline_complete = (
            total_v > 0
            and covered_v >= total_v
            and (audio_total == 0 or audio_cached >= audio_total)
        )
        playable_h = uniform_h or best_single_h or int(meta.get("preferred_height") or 0)

        res = {
            "video_id": vid,
            "asset_id": str(meta.get("asset_id") or master.get("asset_id") or ""),
            "total_video_segs": total_v,
            "covered_video_segs": covered_v,
            "missing_video_indices": missing_v,
            "audio_total": audio_total,
            "audio_cached": audio_cached,
            "missing_audio_indices": missing_a,
            "per_height_present": per_height_present,
            "best_single_height": best_single_h,
            "uniform_complete_height": uniform_h,
            "playable_height": playable_h,
            "video_percent": vpct,
            "audio_percent": apct,
            "percent": combined_pct,
            "offline_complete": offline_complete,
            "offline_ready": covered_v > 0,
            "has_master": True,
            "video_variants": v_vars,
            "audio_variant": audio_var,
            "slot_plan": slot_plan,
            "audio_entries": audio_entries,
            "ref_entries": ref_entries,
        }
        with self._cov_lock:
            self._coverage_cache[vid] = (now, res)
        return res

    # ------------------------------------------------------------------
    # Offline HLS Master / Variant Synthesis (Cross-Quality Glitch-Free!)
    # ------------------------------------------------------------------

    def build_offline_master(self, video_id: str, allow_online_gaps: bool = False) -> Optional[str]:
        """Synthesize a clean local HLS master playlist backed by Watch Cache segments."""
        cov = self.inspect_video_coverage(video_id, force=False)
        if not cov.get("has_master") or not cov.get("offline_ready"):
            return None
        vid_q = quote(str(video_id), safe="")
        gaps_q = "1" if allow_online_gaps else "0"
        h = cov.get("playable_height") or 720
        w = {1080: 1920, 720: 1280, 480: 854, 360: 640, 240: 426, 180: 320}.get(int(h), 1280)
        lines = ["#EXTM3U", "#EXT-X-VERSION:3"]
        has_audio = bool(cov.get("audio_variant")) and bool(cov.get("audio_entries"))
        if has_audio:
            lines.append(
                f'#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID="group_audio",NAME="Audio",DEFAULT=YES,AUTOSELECT=YES,'
                f'URI="/api/hls/offline_variant?video_id={vid_q}&track=audio&gaps={gaps_q}"'
            )
            lines.append(
                f'#EXT-X-STREAM-INF:BANDWIDTH=1500000,RESOLUTION={w}x{h},AUDIO="group_audio"'
            )
        else:
            lines.append(f"#EXT-X-STREAM-INF:BANDWIDTH=1500000,RESOLUTION={w}x{h}")
        lines.append(f"/api/hls/offline_variant?video_id={vid_q}&track=video&gaps={gaps_q}")
        return "\n".join(lines) + "\n"

    def build_offline_variant(self, video_id: str, track: str = "video", allow_online_gaps: bool = False) -> Optional[str]:
        """
        Synthesize a glitch-free media playlist from Watch Cache.
        Automatically inserts #EXT-X-DISCONTINUITY whenever cached resolution changes across ABR slots.
        """
        cov = self.inspect_video_coverage(video_id, force=False)
        if not cov.get("has_master"):
            return None

        if track == "audio":
            entries = cov.get("audio_entries") or []
            if not entries:
                return None
            max_d = max((int(e.get("duration") or 8) + 1 for e in entries), default=10)
            lines = [
                "#EXTM3U",
                "#EXT-X-VERSION:3",
                f"#EXT-X-TARGETDURATION:{max_d}",
                "#EXT-X-MEDIA-SEQUENCE:0",
                "#EXT-X-PLAYLIST-TYPE:VOD",
            ]
            skipped = False
            for ent in entries:
                if ent.get("disk_path") or allow_online_gaps:
                    if skipped:
                        lines.append("#EXT-X-DISCONTINUITY")
                        skipped = False
                    lines.append(f"#EXTINF:{float(ent.get('duration') or 8.0):.6f},")
                    lines.append(f"/api/hls/segment?url={quote(ent['uri'], safe='')}")
                else:
                    skipped = True
            lines.append("#EXT-X-ENDLIST")
            return "\n".join(lines) + "\n"

        # Video track
        slot_plan = cov.get("slot_plan") or []
        ref_entries = cov.get("ref_entries") or []
        if not slot_plan:
            return None

        # Choose fallback variant URL for online gap pulling (if playing partial while online)
        v_vars = cov.get("video_variants") or []
        target_h = cov.get("playable_height") or 360
        fallback_var = next((v for v in v_vars if v["height"] == target_h), v_vars[-1] if v_vars else None)
        fallback_base = normalize_url_path(fallback_var["uri"].split("?", 1)[0]) if fallback_var else ""

        max_d = max(
            (int((s.get("duration") if s else 8) or 8) + 1 for s in slot_plan),
            default=12,
        )
        lines = [
            "#EXTM3U",
            "#EXT-X-VERSION:3",
            f"#EXT-X-TARGETDURATION:{max_d}",
            "#EXT-X-MEDIA-SEQUENCE:0",
            "#EXT-X-PLAYLIST-TYPE:VOD",
        ]

        prev_h: Optional[int] = None
        skipped_gap = False
        for idx, slot in enumerate(slot_plan):
            if slot is not None:
                cur_h = int(slot.get("height") or 0)
                if skipped_gap or (prev_h is not None and cur_h != prev_h):
                    lines.append("#EXT-X-DISCONTINUITY")
                    skipped_gap = False
                lines.append(f"#EXTINF:{float(slot.get('duration') or 8.0):.6f},")
                lines.append(f"/api/hls/segment?url={quote(slot['uri'], safe='')}")
                prev_h = cur_h
            elif allow_online_gaps and fallback_base and idx < len(ref_entries):
                ent = ref_entries[idx]
                abs_u = normalize_url_path(urljoin(fallback_base, ent["rel"]))
                if skipped_gap or (prev_h is not None and target_h != prev_h):
                    lines.append("#EXT-X-DISCONTINUITY")
                    skipped_gap = False
                lines.append(f"#EXTINF:{float(ent.get('duration') or 8.0):.6f},")
                lines.append(f"/api/hls/segment?url={quote(abs_u, safe='')}")
                prev_h = target_h
            else:
                skipped_gap = True

        lines.append("#EXT-X-ENDLIST")
        return "\n".join(lines) + "\n"

    # ------------------------------------------------------------------
    # Segment Disk & RAM Cache Read / Write
    # ------------------------------------------------------------------

    def get_cached_segment(self, url: str) -> Optional[Tuple[bytes, str, str]]:
        """
        Check RAM prefetch cushion first, then disk Watch Cache.
        Returns (data, content_type, source: 'RAM'|'DISK') or None.
        """
        self.sync_root_if_changed()
        asset_id, c_path, ext = canonical_url_info(url)

        with self._ram_lock:
            ram_hit = self._ram_cache.get(c_path)
            if ram_hit is not None:
                self._ram_cache.move_to_end(c_path)
                return ram_hit[0], ram_hit[1], "RAM"

        if self.web_mode:
            return None
        seg_path = self._find_existing_segment_path(c_path)
        if seg_path is not None:
            try:
                data = seg_path.read_bytes()
                if data:
                    with self._lock:
                        vid = self._asset_to_video.get(asset_id)
                        if vid and vid in self._videos:
                            self._videos[vid]["last_accessed"] = time.time()
                            self._dirty = True
                    return data, content_type_for_ext(ext), "DISK"
            except Exception:
                pass
        return None

    def _find_sibling_quality_segment(self, url: str) -> Optional[Tuple[bytes, str]]:
        """Offline fallback: if requested quality segment is missing, serve same segment from another cached quality."""
        if self.web_mode:
            return None
        asset_id, c_path, ext = canonical_url_info(url)
        if is_audio_or_sub_path(c_path) or asset_id == "misc":
            return None
        with self._lock:
            vid = self._asset_to_video.get(asset_id)
        if not vid:
            return None
        master = self.get_cached_master(vid)
        if not master:
            return None
        seg_name = c_path.rsplit("/", 1)[-1]
        v_vars, _ = parse_master_variants(master["raw_base"], master["master_text"])
        for vv in v_vars:
            alt_url = normalize_url_path(urljoin(vv["uri"], seg_name))
            _, alt_cpath, _ = canonical_url_info(alt_url)
            if alt_cpath == c_path:
                continue
            p = self._find_existing_segment_path(alt_cpath)
            if p is not None:
                try:
                    data = p.read_bytes()
                    if data:
                        return data, content_type_for_ext(ext)
                except Exception:
                    pass
        return None

    def _put_ram(self, c_path: str, data: bytes, ctype: str) -> None:
        if len(data) > 12 * 1024 * 1024:
            return
        with self._ram_lock:
            if c_path in self._ram_cache:
                old_d, _ = self._ram_cache.pop(c_path)
                self._ram_bytes -= len(old_d)
            self._ram_cache[c_path] = (data, ctype)
            self._ram_bytes += len(data)
            while self._ram_bytes > self._ram_max_bytes and len(self._ram_cache) > 1:
                _, (ev_d, _) = self._ram_cache.popitem(last=False)
                self._ram_bytes -= len(ev_d)

    def _evict_oldest_asset_unlocked(self, protect_asset_id: str) -> bool:
        """Evict least-recently-used watched video asset when policy == 'auto_evict'."""
        candidates = [
            (meta.get("last_accessed", 0.0), vid, str(meta.get("asset_id") or ""))
            for vid, meta in self._videos.items()
            if str(meta.get("asset_id") or "") and str(meta.get("asset_id") or "") != protect_asset_id
            and (meta.get("cached_bytes") or 0) > 0
        ]
        if not candidates:
            return False
        candidates.sort(key=lambda x: x[0])
        _, old_vid, old_aid = candidates[0]
        asset_dir = self._cache_root / "segments" / old_aid
        freed = 0
        freed_cnt = 0
        if asset_dir.exists():
            for f in asset_dir.iterdir():
                if f.is_file():
                    freed += f.stat().st_size
                    freed_cnt += 1
            shutil.rmtree(asset_dir, ignore_errors=True)
        mpath = self._manifest_master_path(old_vid)
        if mpath.is_file():
            freed += mpath.stat().st_size
            mpath.unlink(missing_ok=True)
        self._total_bytes = max(0, self._total_bytes - freed)
        self._segment_count = max(0, self._segment_count - freed_cnt)
        if old_vid in self._videos:
            self._videos[old_vid]["cached_bytes"] = 0
            self._videos[old_vid]["cached_video_segs"] = 0
        self._dirty = True
        self._invalidate_coverage(old_vid)
        logger.info(f"StreamCache LRU evicted video={old_vid} (asset={old_aid}, freed {freed / (1024*1024):.1f} MB)")
        return freed > 0

    def save_segment(self, url: str, data: bytes, ctype: str, check_autocomplete: bool = True) -> str:
        """
        Store a fetched segment into RAM cushion and onto disk if Watch Cache is enabled & within GB cap.
        Returns status tag: 'SAVED' | 'EXISTS' | 'LIMIT_REACHED' | 'DISABLED'.
        """
        if not data:
            return "DISABLED"
        self.sync_root_if_changed()
        asset_id, c_path, ext = canonical_url_info(url)
        self._put_ram(c_path, data, ctype or content_type_for_ext(ext))

        if not self.is_enabled():
            return "DISABLED"

        parent_pl = None
        with self._pl_lock:
            loc = self._seg_to_pl.get(c_path)
            if loc:
                parent_pl = loc[0]
        is_non_video = is_audio_or_sub_path(c_path) or (parent_pl in self._non_video_variants if parent_pl else False)
        seg_height = (
            (self._variant_heights.get(parent_pl) if parent_pl else None)
            or guess_height_from_path(c_path)
            or 0
        )

        seg_path = self._segment_path(c_path, force_non_video=is_non_video)
        vid_to_check: Optional[str] = None
        with self._lock:
            if self._find_existing_segment_path(c_path) is not None:
                return "EXISTS"

            limit = self.max_bytes()
            if self._total_bytes + len(data) > limit:
                if self.policy() == "auto_evict":
                    while self._total_bytes + len(data) > limit:
                        if not self._evict_oldest_asset_unlocked(asset_id):
                            break
                if self._total_bytes + len(data) > limit:
                    return "LIMIT_REACHED"

            try:
                seg_path.parent.mkdir(parents=True, exist_ok=True)
                tmp = seg_path.with_suffix(ext + ".tmp")
                tmp.write_bytes(data)
                os.replace(tmp, seg_path)
                self._total_bytes += len(data)
                self._segment_count += 1

                vid = self._asset_to_video.get(asset_id)
                if vid and vid in self._videos:
                    entry = self._videos[vid]
                    entry["cached_bytes"] = int(entry.get("cached_bytes") or 0) + len(data)
                    entry["last_accessed"] = time.time()
                    if not is_non_video:
                        entry["cached_video_segs"] = int(entry.get("cached_video_segs") or 0) + 1
                        if seg_height:
                            hc = entry.setdefault("height_counts", {})
                            hk = str(seg_height)
                            hc[hk] = int(hc.get(hk) or 0) + 1
                            best_h = max(hc.items(), key=lambda kv: kv[1])[0]
                            entry["preferred_height"] = int(best_h)
                        cnt = self._save_counter_per_vid.get(vid, 0) + 1
                        self._save_counter_per_vid[vid] = cnt
                        if check_autocomplete and cnt % 6 == 0:
                            vid_to_check = vid
                self._dirty = True
                self._save_index_unlocked(force=False)
            except Exception as exc:
                logger.warning(f"Failed writing segment cache {seg_path}: {exc}")
                return "DISABLED"

        if vid_to_check:
            self._invalidate_coverage(vid_to_check)
            self.maybe_schedule_auto_complete(vid_to_check)
        else:
            with self._lock:
                v_inv = self._asset_to_video.get(asset_id)
            if v_inv:
                self._invalidate_coverage(v_inv)
        return "SAVED"

    # ------------------------------------------------------------------
    # Resilient Segment Fetch + Auto Token Refresh + Parallel Prefetch
    # ------------------------------------------------------------------

    def get_fresh_token_for_url(self, url: str, force_refresh: bool = False) -> Optional[str]:
        asset_id, _, _ = canonical_url_info(url)
        return self._get_fresh_token_for_asset(asset_id, force_refresh=force_refresh)

    def _get_fresh_token_for_asset(self, asset_id: str, force_refresh: bool = False) -> Optional[str]:
        if not asset_id or asset_id == "misc":
            return None
        with self._token_lock:
            cached = self._fresh_tokens.get(asset_id)
            if cached and not force_refresh and (time.monotonic() - cached[0] < 180.0):
                return cached[1]

            raw_playlist = f"https://vod.prod.forja.ma/vod/SNRT/{asset_id}/playlist.m3u8"
            try:
                resp = self.api.session.get(SIGNER_URL, params={"url": raw_playlist}, timeout=(8, 15))
                if resp.status_code == 200:
                    tok = resp.text.strip()
                    if tok.startswith("http"):
                        tok_q = urlparse(tok).query
                    elif "=" in tok:
                        tok_q = tok.lstrip("?")
                    else:
                        tok_q = ""
                    if tok_q:
                        self._fresh_tokens[asset_id] = (time.monotonic(), tok_q)
                        logger.info(f"Auto-refreshed expired BunnyCDN token for SNRT asset {asset_id}")
                        return tok_q
            except Exception as exc:
                logger.warning(f"Token auto-refresh failed for asset {asset_id}: {exc}")
        return None

    def _fetch_upstream_with_retry(self, url: str) -> Tuple[Optional[bytes], str, int]:
        asset_id, _, ext = canonical_url_info(url)
        clean_base = normalize_url_path(url.split("?", 1)[0])
        current_url = url

        with self._token_lock:
            cached_tok = self._fresh_tokens.get(asset_id)
            if cached_tok and (time.monotonic() - cached_tok[0] < 240.0):
                current_url = append_query(clean_base, cached_tok[1])

        last_status = 502
        for attempt in range(4):
            try:
                resp = self.api.session.get(current_url, timeout=(8, 25))
                last_status = resp.status_code
                if resp.status_code == 200 and resp.content:
                    ctype = resp.headers.get("Content-Type") or content_type_for_ext(ext)
                    return resp.content, ctype, 200
                if resp.status_code in (401, 403) and attempt < 2:
                    fresh = self._get_fresh_token_for_asset(asset_id, force_refresh=True)
                    if fresh:
                        current_url = append_query(clean_base, fresh)
                        continue
                if resp.status_code in (404, 410):
                    return None, "text/plain", resp.status_code
            except Exception as exc:
                logger.debug(f"Segment fetch retry {attempt + 1}/4 for {clean_base}: {exc}")
            time.sleep(0.35 * (attempt + 1))

        return None, "text/plain", last_status

    def get_or_fetch_segment(self, url: str, trigger_prefetch: bool = True) -> Tuple[Optional[bytes], str, int, str]:
        """
        Main entry point for /api/hls/segment.
        1. Instant return from RAM/Disk Watch Cache if present (0ms, zero internet).
        2. Coalesces with any in-flight look-ahead prefetch for the same segment.
        3. Otherwise fetches resiliently with auto-reauth & saves to disk Watch Cache if enabled.
        4. If offline/failed, checks sibling quality cache on disk so ABR-switched episodes play offline!
        """
        if trigger_prefetch:
            self.note_live_stream_activity()
        hit = self.get_cached_segment(url)
        if hit is not None:
            data, ctype, src = hit
            if trigger_prefetch:
                self.trigger_prefetch_ahead(url)
            return data, ctype, 200, f"HIT-{src}"

        _, c_path, _ = canonical_url_info(url)

        wait_ev: Optional[threading.Event] = None
        is_owner = False
        with self._inflight_lock:
            existing = self._inflight.get(c_path)
            if existing is not None:
                wait_ev = existing
            else:
                wait_ev = threading.Event()
                self._inflight[c_path] = wait_ev
                is_owner = True

        if not is_owner:
            wait_ev.wait(timeout=35.0)
            hit_after = self.get_cached_segment(url)
            if hit_after is not None:
                if trigger_prefetch:
                    self.trigger_prefetch_ahead(url)
                return hit_after[0], hit_after[1], 200, f"HIT-{hit_after[2]}"
            with self._inflight_lock:
                res = self._inflight_results.get(c_path)
            if res and res[0] is not None:
                if trigger_prefetch:
                    self.trigger_prefetch_ahead(url)
                return res[0], res[1], res[2], "HIT-COALESCED"

        try:
            data, ctype, status = self._fetch_upstream_with_retry(url)
            cache_tag = "MISS"
            if status == 200 and data:
                save_res = self.save_segment(url, data, ctype)
                cache_tag = f"MISS-{save_res}"
            else:
                # Offline cross-quality fallback: serve cached sibling quality if present
                sib = self._find_sibling_quality_segment(url)
                if sib is not None:
                    data, ctype = sib
                    status = 200
                    cache_tag = "HIT-DISK-ALT"
            with self._inflight_lock:
                self._inflight_results[c_path] = (data, ctype, status)
                if len(self._inflight_results) > 64:
                    oldest_key = next(iter(self._inflight_results))
                    self._inflight_results.pop(oldest_key, None)
            if trigger_prefetch and status == 200:
                self.trigger_prefetch_ahead(url)
            return data, ctype, status, cache_tag
        finally:
            if is_owner:
                wait_ev.set()
                with self._inflight_lock:
                    self._inflight.pop(c_path, None)

    def _prefetch_one(self, url: str) -> None:
        if self._shutdown:
            return
        if self.get_cached_segment(url) is not None:
            return
        try:
            self.get_or_fetch_segment(url, trigger_prefetch=False)
        except Exception:
            pass

    def trigger_prefetch_ahead(self, current_seg_url: str) -> None:
        if self._shutdown:
            return
        if not self.is_slow_wifi_mode() and not self.is_enabled():
            return
        count = 3 if self.is_slow_wifi_mode() else 2
        _, c_seg, _ = canonical_url_info(current_seg_url)
        upcoming: List[str] = []
        with self._pl_lock:
            loc = self._seg_to_pl.get(c_seg)
            if loc:
                pl_key, idx = loc
                urls = self._playlists.get(pl_key)
                if urls:
                    upcoming = urls[idx + 1 : idx + 1 + count]
        for next_url in upcoming:
            if self.get_cached_segment(next_url) is None:
                _, c_next, _ = canonical_url_info(next_url)
                with self._inflight_lock:
                    already_running = c_next in self._inflight
                if not already_running:
                    try:
                        self._prefetch_pool.submit(self._prefetch_one, next_url)
                    except RuntimeError:
                        break

    # ------------------------------------------------------------------
    # >= 85% Smart Auto-Complete ("Intro & Outro Auto-Filler")
    # ------------------------------------------------------------------

    def _startup_auto_complete_scan(self) -> None:
        if self._shutdown or self.web_mode or not self.is_enabled() or not self.is_auto_complete_enabled():
            return
        with self._lock:
            vids = list(self._videos.keys())
        for vid in vids:
            if self._shutdown:
                break
            self.maybe_schedule_auto_complete(vid)

    def maybe_schedule_auto_complete(self, video_id: str) -> bool:
        """Automatically queue missing intro/outro & audio segments once video hits >=85% cached."""
        if self._shutdown or self.web_mode or not self.is_enabled() or not self.is_auto_complete_enabled():
            return False
        vid = str(video_id)
        if not vid or vid == "trailer":
            return False

        with self._lock:
            if self._total_bytes >= self.max_bytes() and self.policy() == "stop":
                return False

        now = time.monotonic()
        with self._complete_lock:
            if vid in self._completing:
                return False
            last_try = self._complete_cooldown.get(vid, 0.0)
            if now - last_try < 300.0:
                return False

        cov = self.inspect_video_coverage(vid, force=False)
        if cov.get("offline_complete") or not cov.get("has_master"):
            return False
        threshold = self.auto_complete_threshold()
        if int(cov.get("video_percent") or 0) < threshold and int(cov.get("percent") or 0) < threshold:
            return False

        return self.trigger_complete_video(vid, reason="auto")

    def trigger_complete_video(self, video_id: str, reason: str = "manual") -> bool:
        """Start background completion for a cached video (fetches ONLY missing segments + audio)."""
        if self._shutdown or self.web_mode:
            return False
        vid = str(video_id)
        with self._lock:
            if vid not in self._videos:
                return False
            if self._total_bytes >= self.max_bytes() and self.policy() == "stop":
                return False

        with self._complete_lock:
            if vid in self._completing:
                return True
            self._completing[vid] = {
                "video_id": vid,
                "status": "completing",
                "reason": reason,
                "done": 0,
                "total": 0,
                "percent": 0,
            }

        try:
            self._complete_pool.submit(self._run_complete_video, vid, reason)
            return True
        except RuntimeError:
            with self._complete_lock:
                self._completing.pop(vid, None)
            return False

    def _run_complete_video(self, video_id: str, reason: str) -> None:
        vid = str(video_id)
        try:
            # Wait politely until the user is NOT actively watching a video (0 bytes/sec while watching!)
            if not self._wait_until_idle(vid, reason, 0, 0):
                return

            cov = self.inspect_video_coverage(vid, force=True)
            if cov.get("offline_complete"):
                return

            master = self.get_cached_master(vid)
            if not master:
                return
            asset_id = str(master.get("asset_id") or cov.get("asset_id") or "")
            fresh_tok = self._get_fresh_token_for_asset(asset_id, force_refresh=False)
            if not fresh_tok:
                fresh_tok = self._get_fresh_token_for_asset(asset_id, force_refresh=True)
            if not fresh_tok:
                raise RuntimeError("Offline or unable to sign stream for auto-complete")

            v_vars = cov.get("video_variants") or []
            a_var = cov.get("audio_variant")
            per_h = cov.get("per_height_present") or {}
            total_v = int(cov.get("total_video_segs") or 0)

            best_h = int(cov.get("best_single_height") or 0)
            target_h = best_h or int(cov.get("playable_height") or 360)
            target_var = next((v for v in v_vars if v["height"] == target_h), v_vars[-1] if v_vars else None)

            if target_var and not self.get_cached_variant(target_var["uri"]):
                if not self._wait_until_idle(vid, reason, 0, 0):
                    return
                v_url = append_query(target_var["uri"], fresh_tok)
                resp = self.api.session.get(v_url, timeout=(8, 18))
                if resp.status_code == 200 and resp.text:
                    ents = parse_media_entries(target_var["uri"], resp.text)
                    self.register_variant_playlist(
                        v_url,
                        resp.text,
                        [append_query(e["uri"], fresh_tok) for e in ents],
                    )
                    cov = self.inspect_video_coverage(vid, force=True)

            if a_var and not self.get_cached_variant(a_var["uri"]):
                if not self._wait_until_idle(vid, reason, 0, 0):
                    return
                a_url = append_query(a_var["uri"], fresh_tok)
                resp = self.api.session.get(a_url, timeout=(8, 18))
                if resp.status_code == 200 and resp.text:
                    ents = parse_media_entries(a_var["uri"], resp.text)
                    self.register_variant_playlist(
                        a_url,
                        resp.text,
                        [append_query(e["uri"], fresh_tok) for e in ents],
                    )
                    cov = self.inspect_video_coverage(vid, force=True)

            missing_urls: List[str] = []
            finish_uniform = (
                target_var is not None
                and total_v > 0
                and per_h.get(target_h, 0) >= int(total_v * 0.70)
            )
            if target_var:
                v_text = self.get_cached_variant(target_var["uri"])
                v_ents = parse_media_entries(target_var["uri"], v_text or "")
                missing_idx_set = set(cov.get("missing_video_indices") or [])
                for idx, ent in enumerate(v_ents):
                    if finish_uniform:
                        if self._find_existing_segment_path(ent["cpath"]) is None:
                            missing_urls.append(append_query(ent["uri"], fresh_tok))
                    else:
                        if idx in missing_idx_set and self._find_existing_segment_path(ent["cpath"]) is None:
                            missing_urls.append(append_query(ent["uri"], fresh_tok))

            for ent in cov.get("audio_entries") or []:
                if not ent.get("disk_path") and self._find_existing_segment_path(ent["cpath"]) is None:
                    missing_urls.append(append_query(ent["uri"], fresh_tok))

            total_missing = len(missing_urls)
            if total_missing == 0:
                self._invalidate_coverage(vid)
                return

            logger.info(
                f"WatchCache auto-complete ({reason}) video={vid}: fetching {total_missing} missing segment(s) "
                f"(target={target_h}p, uniform={finish_uniform}, idle-only)"
            )

            done_cnt = 0
            limit_hit = False

            def _update_prog() -> None:
                cur_cov = self.inspect_video_coverage(vid, force=True)
                prog = {
                    "video_id": vid,
                    "status": "completing",
                    "reason": reason,
                    "done": done_cnt,
                    "total": total_missing,
                    "percent": cur_cov.get("percent", 0),
                }
                with self._complete_lock:
                    if vid in self._completing:
                        self._completing[vid] = prog
                self._emit_event("cache_update", {"video_id": vid, "completing": prog, "stats": self.get_stats()})

            _update_prog()

            # Strictly idle-only sequential fetch: pauses immediately with 0 bytes/s if user starts watching!
            for u in missing_urls:
                if self._shutdown or limit_hit:
                    break
                if not self._wait_until_idle(vid, reason, done_cnt, total_missing):
                    break
                data, ctype, status = self._fetch_upstream_with_retry(u)
                if status == 200 and data:
                    save_res = self.save_segment(u, data, ctype, check_autocomplete=False)
                    if save_res == "LIMIT_REACHED":
                        limit_hit = True
                        logger.info(f"WatchCache auto-complete paused for video={vid}: storage cap reached")
                        break
                done_cnt += 1
                if done_cnt % 2 == 0 or done_cnt == total_missing:
                    _update_prog()

            final_cov = self.inspect_video_coverage(vid, force=True)
            with self._lock:
                if vid in self._videos and final_cov.get("offline_complete"):
                    self._videos[vid]["auto_completed"] = True
                    self._dirty = True
                    self._save_index_unlocked(force=True)
            logger.info(
                f"WatchCache auto-complete finished video={vid}: {final_cov.get('percent')}% "
                f"(offline_complete={final_cov.get('offline_complete')})"
            )
        except Exception as exc:
            logger.warning(f"WatchCache auto-complete error for video={vid}: {exc}")
            with self._complete_lock:
                self._complete_cooldown[vid] = time.monotonic()
        finally:
            with self._complete_lock:
                self._completing.pop(vid, None)
            self._invalidate_coverage(vid)
            self._emit_event("cache_update", {"video_id": vid, "completing": None, "stats": self.get_stats()})

    # ------------------------------------------------------------------
    # Instant Zero-Internet Local Export to MP4
    # ------------------------------------------------------------------

    def export_video_to_mp4(self, video_id: str) -> Dict[str, Any]:
        """Remux a cached video's local .ts segments straight into an MP4 file with zero network usage."""
        if self.web_mode:
            raise RuntimeError("MP4 export is unavailable in Web Mode.")
        ffmpeg_bin = find_ffmpeg()
        if not ffmpeg_bin:
            raise RuntimeError("FFmpeg not found.")

        vid = str(video_id)
        cov = self.inspect_video_coverage(vid, force=True)
        slot_plan = [s for s in (cov.get("slot_plan") or []) if s is not None]
        if not slot_plan:
            raise RuntimeError("No cached video segments available to export.")

        with self._lock:
            meta = dict(self._videos.get(vid) or {})

        show_name = str(meta.get("show_name") or "").strip()
        title = str(meta.get("title") or f"Forja_{vid}").strip()
        s_num = int(meta.get("season_number") or 0)
        e_num = int(meta.get("episode_number") or 0)
        organize = bool(self.config.get("organize_by_show", True))
        dl_root = Path(str(self.config.get("download_dir") or "")).expanduser().resolve()

        if show_name and organize:
            out_dir = dl_root / _safe_filename(show_name)
            if s_num > 0:
                out_dir = out_dir / f"Saison {s_num:02d}"
        else:
            out_dir = dl_root
        out_dir.mkdir(parents=True, exist_ok=True)

        if show_name and s_num > 0 and e_num > 0:
            fname = _safe_filename(f"S{s_num:02d}E{e_num:02d} - {title}") + ".mp4"
        else:
            fname = _safe_filename(title) + ".mp4"
        out_path = out_dir / fname

        # Check if all cached video segments share the same height -> lossless instant copy!
        heights_used = {int(s.get("height") or 0) for s in slot_plan if s.get("height")}
        uniform = len(heights_used) <= 1

        tmp_dir = Path(tempfile.mkdtemp(prefix="forja_cache_mp4_"))
        try:
            def _write_local_m3u8(dest: Path, segs: List[Dict[str, Any]]) -> None:
                max_d = max((int(s.get("duration") or 10) + 1 for s in segs), default=12)
                lines = [
                    "#EXTM3U",
                    "#EXT-X-VERSION:3",
                    f"#EXT-X-TARGETDURATION:{max_d}",
                    "#EXT-X-MEDIA-SEQUENCE:0",
                    "#EXT-X-PLAYLIST-TYPE:VOD",
                ]
                prev_h = None
                for s in segs:
                    ch = s.get("height")
                    if prev_h is not None and ch and ch != prev_h:
                        lines.append("#EXT-X-DISCONTINUITY")
                    lines.append(f"#EXTINF:{float(s.get('duration') or 8.0):.6f},")
                    lines.append(Path(s["disk_path"]).as_posix())
                    prev_h = ch
                lines.append("#EXT-X-ENDLIST")
                dest.write_text("\n".join(lines) + "\n", encoding="utf-8")

            v_m3u8 = tmp_dir / "video.m3u8"
            _write_local_m3u8(v_m3u8, slot_plan)

            audio_segs = [e for e in (cov.get("audio_entries") or []) if e.get("disk_path")]
            cmd = [
                ffmpeg_bin,
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-allowed_extensions",
                "ALL",
                "-protocol_whitelist",
                "file,crypto",
                "-f",
                "hls",
                "-i",
                str(v_m3u8),
            ]
            if audio_segs:
                a_m3u8 = tmp_dir / "audio.m3u8"
                _write_local_m3u8(a_m3u8, audio_segs)
                cmd.extend(
                    [
                        "-allowed_extensions",
                        "ALL",
                        "-protocol_whitelist",
                        "file,crypto",
                        "-f",
                        "hls",
                        "-i",
                        str(a_m3u8),
                        "-map",
                        "0:v:0",
                        "-map",
                        "1:a:0",
                    ]
                )
            else:
                cmd.extend(["-map", "0:v:0", "-map", "0:a:0?"])

            if uniform:
                cmd.extend(["-c:v", "copy", "-c:a", "copy", "-bsf:a", "aac_adtstoasc"])
            else:
                # Normalize mixed ABR resolutions cleanly while keeping audio lossless
                target_h = max(heights_used) if heights_used else 720
                target_w = {1080: 1920, 720: 1280, 480: 854, 360: 640, 180: 320}.get(target_h, 1280)
                cmd.extend(
                    [
                        "-c:v",
                        "libx264",
                        "-preset",
                        "veryfast",
                        "-crf",
                        "22",
                        "-vf",
                        f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,"
                        f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2,setsar=1",
                        "-c:a",
                        "copy",
                        "-bsf:a",
                        "aac_adtstoasc",
                    ]
                )

            tmp_mp4 = out_path.with_suffix(".mp4.tmp")
            cmd.extend(["-movflags", "+faststart", "-f", "mp4", str(tmp_mp4)])
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600, creationflags=creationflags)
            if proc.returncode != 0 or not tmp_mp4.is_file() or tmp_mp4.stat().st_size == 0:
                err = (proc.stderr or "FFmpeg remux failed").strip()
                raise RuntimeError(f"MP4 export failed: {err}")

            os.replace(tmp_mp4, out_path)
            sz = out_path.stat().st_size

            with self._lock:
                if vid in self._videos:
                    self._videos[vid]["exported_mp4_path"] = str(out_path)
                    self._dirty = True
                    self._save_index_unlocked(force=True)

            logger.info(f"Exported cached video={vid} to {out_path} ({sz / (1024*1024):.1f} MB, uniform={uniform})")
            self._emit_event("cache_update", {"video_id": vid, "exported_mp4_path": str(out_path), "stats": self.get_stats()})
            return {
                "ok": True,
                "video_id": vid,
                "output_path": str(out_path),
                "filename": out_path.name,
                "size_bytes": sz,
                "uniform_lossless": uniform,
            }
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    # ------------------------------------------------------------------
    # Status, Listing, Single-Video Delete & Clear All
    # ------------------------------------------------------------------

    def get_video_status(self, video_id: str) -> Dict[str, Any]:
        self.sync_root_if_changed()
        vid = str(video_id)
        with self._lock:
            meta = dict(self._videos.get(vid) or {})
        if not meta:
            return {
                "video_id": vid,
                "cached_segments": 0,
                "total_segments": 0,
                "percent": 0,
                "cached_bytes": 0,
                "preferred_height": 0,
                "offline_ready": False,
                "offline_complete": False,
                "completing": None,
            }

        cov = self.inspect_video_coverage(vid, force=False)
        with self._complete_lock:
            comp = dict(self._completing[vid]) if vid in self._completing else None

        return {
            "video_id": vid,
            "cached_segments": cov["covered_video_segs"],
            "total_segments": cov["total_video_segs"],
            "audio_cached": cov["audio_cached"],
            "audio_total": cov["audio_total"],
            "percent": cov["percent"],
            "cached_bytes": int(meta.get("cached_bytes") or 0),
            "preferred_height": cov["playable_height"] or int(meta.get("preferred_height") or 0),
            "offline_ready": bool(cov["offline_ready"]),
            "offline_complete": bool(cov["offline_complete"]),
            "auto_completed": bool(meta.get("auto_completed", False)),
            "completing": comp,
        }

    def get_videos_status_map(self, video_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        return {str(vid): self.get_video_status(str(vid)) for vid in video_ids}

    def list_cached_videos(self) -> List[Dict[str, Any]]:
        """List every video saved in Watch Cache with full offline playback metadata & coverage."""
        if self.web_mode:
            return []
        self.sync_root_if_changed()
        with self._lock:
            snapshot = [(vid, dict(meta)) for vid, meta in self._videos.items()]

        items: List[Dict[str, Any]] = []
        for vid, meta in snapshot:
            if int(meta.get("cached_bytes") or 0) <= 0:
                continue
            cov = self.inspect_video_coverage(vid, force=False)
            if not cov.get("offline_ready"):
                continue
            with self._complete_lock:
                comp = dict(self._completing[vid]) if vid in self._completing else None

            s_num = int(meta.get("season_number") or 0)
            e_num = int(meta.get("episode_number") or 0)
            show_name = str(meta.get("show_name") or "").strip()
            raw_title = str(meta.get("title") or "").strip()
            if not raw_title:
                raw_title = f"Forja #{vid}"
            if show_name and s_num > 0 and e_num > 0:
                display_title = f"S{s_num:02d}E{e_num:02d} · {raw_title}"
            else:
                display_title = raw_title

            h = cov["playable_height"] or int(meta.get("preferred_height") or 0)
            cached_bytes = int(meta.get("cached_bytes") or 0)
            exp_path = str(meta.get("exported_mp4_path") or "")
            if exp_path and not Path(exp_path).is_file():
                exp_path = ""

            items.append(
                {
                    "id": f"cache_{vid}",
                    "source": "watch_cache",
                    "video_id": vid,
                    "asset_id": str(meta.get("asset_id") or cov.get("asset_id") or ""),
                    "title": display_title,
                    "raw_title": raw_title,
                    "show_name": show_name,
                    "season_label": f"Saison {s_num:02d}" if s_num > 0 else "",
                    "season_number": s_num,
                    "episode_number": e_num,
                    "slug": str(meta.get("slug") or ""),
                    "year": str(meta.get("year") or ""),
                    "duration": int(meta.get("duration") or 0),
                    "is_series": bool(meta.get("is_series", bool(show_name))),
                    "quality": f"{h}p" if h > 0 else "HLS",
                    "preferred_height": h,
                    "size_bytes": cached_bytes,
                    "size_mb": round(cached_bytes / (1024 * 1024), 1),
                    "percent": cov["percent"],
                    "covered_video_segs": cov["covered_video_segs"],
                    "total_video_segs": cov["total_video_segs"],
                    "audio_cached": cov["audio_cached"],
                    "audio_total": cov["audio_total"],
                    "offline_complete": bool(cov["offline_complete"]),
                    "offline_ready": True,
                    "auto_completed": bool(meta.get("auto_completed", False)),
                    "completing": comp,
                    "exported_mp4_path": exp_path,
                    "thumb": f"/api/stream_cache/thumb/{quote(vid, safe='')}",
                    "remote_thumb": str(meta.get("thumb") or ""),
                    "modified": float(meta.get("last_accessed") or 0.0),
                }
            )

        items.sort(key=lambda x: x["modified"], reverse=True)
        return items

    def delete_video(self, video_id: str) -> int:
        """Delete a single video's cached segments and manifests from disk without clearing other videos."""
        if self.web_mode:
            return 0
        self.sync_root_if_changed()
        vid = str(video_id)
        freed = 0
        freed_segs = 0

        with self._lock:
            meta = self._videos.pop(vid, None)
            if not meta:
                return 0
            aid = str(meta.get("asset_id") or "")
            if aid and self._asset_to_video.get(aid) == vid:
                self._asset_to_video.pop(aid, None)

            # Remove cached variant manifests belonging to this master
            master = self.get_cached_master(vid)
            if master:
                v_vars, a_vars = parse_master_variants(master.get("raw_base", ""), master.get("master_text", ""))
                for v in v_vars + a_vars:
                    vp = self._manifest_variant_path(v["cpath"])
                    if vp.is_file():
                        freed += vp.stat().st_size
                        vp.unlink(missing_ok=True)

            mpath = self._manifest_master_path(vid)
            if mpath.is_file():
                freed += mpath.stat().st_size
                mpath.unlink(missing_ok=True)

            if aid:
                asset_dir = self._cache_root / "segments" / aid
                if asset_dir.exists():
                    for f in asset_dir.iterdir():
                        if f.is_file():
                            freed += f.stat().st_size
                            freed_segs += 1
                    shutil.rmtree(asset_dir, ignore_errors=True)

            # Remove extracted local frame thumb if any
            local_frame = THUMBS_CACHE_DIR / f"streamcache_{re.sub(r'[^a-zA-Z0-9_-]', '_', vid)}.jpg"
            if local_frame.is_file():
                local_frame.unlink(missing_ok=True)

            self._total_bytes = max(0, self._total_bytes - freed)
            self._segment_count = max(0, self._segment_count - freed_segs)
            self._dirty = True
            self._save_index_unlocked(force=True)

        # Clear RAM segments belonging to this asset
        if aid:
            needle = f"/SNRT/{aid}/"
            with self._ram_lock:
                for k in list(self._ram_cache.keys()):
                    if needle in k:
                        ev_d, _ = self._ram_cache.pop(k)
                        self._ram_bytes -= len(ev_d)

        self._invalidate_coverage(vid)
        logger.info(f"Deleted WatchCache video={vid} (freed {freed / (1024*1024):.1f} MB)")
        self._emit_event("cache_update", {"video_id": vid, "deleted": True, "stats": self.get_stats()})
        return freed

    def get_stats(self) -> Dict[str, Any]:
        self.sync_root_if_changed()
        with self._lock:
            limit = self.max_bytes()
            used = self._total_bytes
            pct = round(min(100.0, (used / limit) * 100.0), 1) if limit > 0 else 0.0
            videos_cached = sum(1 for m in self._videos.values() if (m.get("cached_bytes") or 0) > 0)
            vids = [v for v, m in self._videos.items() if (m.get("cached_bytes") or 0) > 0]
        complete_count = 0
        for vid in vids:
            if self.inspect_video_coverage(vid, force=False).get("offline_complete"):
                complete_count += 1
        with self._complete_lock:
            active_completing = len(self._completing)
        return {
            "enabled": self.is_enabled(),
            "slow_wifi_mode": self.is_slow_wifi_mode(),
            "auto_complete": self.is_auto_complete_enabled(),
            "auto_complete_pct": self.auto_complete_threshold(),
            "dir": str(self._cache_root),
            "used_bytes": used,
            "used_mb": round(used / (1024 * 1024), 1),
            "used_gb": round(used / (1024 ** 3), 2),
            "max_bytes": limit,
            "max_gb": round(limit / (1024 ** 3), 1),
            "percent": pct,
            "limit_reached": used >= limit and self.policy() == "stop",
            "policy": self.policy(),
            "segment_count": self._segment_count,
            "videos_cached": videos_cached,
            "videos_complete": complete_count,
            "active_completing": active_completing,
        }

    def clear_all(self) -> int:
        """Delete all saved watch-cache segments and manifests and reset counters."""
        self.sync_root_if_changed()
        with self._ram_lock:
            self._ram_cache.clear()
            self._ram_bytes = 0
        with self._lock:
            freed = self._total_bytes
            for sub in ("segments", "manifests"):
                target = self._cache_root / sub
                if target.exists():
                    shutil.rmtree(target, ignore_errors=True)
            idx_path = self._cache_root / "index.json"
            if idx_path.is_file():
                idx_path.unlink(missing_ok=True)
            self._total_bytes = 0
            self._segment_count = 0
            self._videos = {}
            self._asset_to_video = {}
            self._dirty = False
        self._invalidate_coverage(None)
        logger.info(f"StreamCache cleared (freed {freed / (1024 * 1024):.1f} MB)")
        self._emit_event("cache_update", {"cleared": True, "stats": self.get_stats()})
        return freed

    def shutdown(self) -> None:
        self._shutdown = True
        self._idle_event.set()
        with self._lock:
            self._save_index_unlocked(force=True)
        for pool in (self._prefetch_pool, self._complete_pool, self._thumb_pool):
            try:
                pool.shutdown(wait=False, cancel_futures=True)
            except Exception:
                pass
