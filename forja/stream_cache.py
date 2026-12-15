"""Smart Watch Cache (segment-level disk persistence with GB cap) & Look-Ahead Prefetcher for Slow Wi-Fi."""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import os
import re
import shutil
import threading
import time
from collections import OrderedDict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

from .api import ForjaAPI, SIGNER_URL, append_query, normalize_url_path
from .config import ConfigManager
from .logger import get_logger

logger = get_logger("Forja.StreamCache")

SNRT_ASSET_RE = re.compile(r"/SNRT/(\d+)/", re.IGNORECASE)
HEIGHT_PATH_RE = re.compile(r"/(1080|720|480|360|240|180)p?(?:/|_|$)", re.IGNORECASE)


def canonical_url_info(url: str) -> Tuple[str, str, str]:
    """
    Strip expiring BunnyCDN tokens and host variations to produce a stable cache key.
    Returns (asset_id, canonical_path, ext).
    Example: 'https://vod.prod.forja.ma//vod/SNRT/169735/720p/seg_01.ts?token=...'
          -> ('169735', '/vod/SNRT/169735/720p/seg_01.ts', '.ts')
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


class StreamCacheManager:
    """
    Caches watched HLS manifests and individual video/audio/subtitle segments on disk
    using token-free canonical keys so rewatching days or weeks later plays saved parts
    instantly from disk and only pulls unwatched parts from the internet.
    Also provides parallel look-ahead prefetching and automatic BunnyCDN token re-signing
    for smooth playback on slow or unstable Wi-Fi.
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
        self._variant_heights: Dict[str, int] = {}  # canonical variant path -> height
        self._non_video_variants: set[str] = set()  # canonical audio/subtitle playlist paths
        self._dirty = False
        self._last_save = 0.0

        # Slow Wi-Fi RAM ring buffer (used for prefetching even when disk Watch Cache is OFF)
        self._ram_lock = threading.Lock()
        self._ram_cache: "OrderedDict[str, Tuple[bytes, str]]" = OrderedDict()
        self._ram_bytes = 0
        self._ram_max_bytes = 28 * 1024 * 1024  # 28 MB max RAM prefetch cushion

        # Playlist look-ahead registry & request coalescing
        self._pl_lock = threading.Lock()
        self._playlists: "OrderedDict[str, List[str]]" = OrderedDict()  # canonical_variant -> [signed_urls]
        self._seg_to_pl: Dict[str, Tuple[str, int]] = {}  # canonical_seg -> (canonical_variant, index)
        self._inflight_lock = threading.Lock()
        self._inflight: Dict[str, threading.Event] = {}
        self._inflight_results: Dict[str, Tuple[Optional[bytes], str, int]] = {}

        # Automatic BunnyCDN token refresh cache per SNRT asset_id
        self._token_lock = threading.Lock()
        self._fresh_tokens: Dict[str, Tuple[float, str]] = {}  # asset_id -> (ts, token_query)

        self._prefetch_pool = concurrent.futures.ThreadPoolExecutor(
            max_workers=3,
            thread_name_prefix="forja-prefetch",
        )
        self._shutdown = False

        if not self.web_mode:
            self._reload_from_disk()

    # ------------------------------------------------------------------
    # Directory & Index Management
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

    def sync_root_if_changed(self) -> None:
        if self.web_mode:
            return
        new_root = self._configured_root()
        with self._lock:
            if new_root != self._cache_root:
                self._save_index_unlocked(force=True)
                self._cache_root = new_root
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
    # Manifest Caching (enables full offline rewatch!)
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

            # Map every variant canonical path -> its height so we know which resolution was cached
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

        # Register in look-ahead prefetcher table
        with self._pl_lock:
            self._playlists[c_var_path] = list(signed_segment_urls)
            self._playlists.move_to_end(c_var_path)
            while len(self._playlists) > 16:
                self._playlists.popitem(last=False)
            for idx, surl in enumerate(signed_segment_urls):
                _, c_seg, _ = canonical_url_info(surl)
                self._seg_to_pl[c_seg] = (c_var_path, idx)
            # Keep segment reverse index bounded
            if len(self._seg_to_pl) > 8000:
                self._seg_to_pl.clear()
                for pk, urls in self._playlists.items():
                    for idx, surl in enumerate(urls):
                        _, c_seg, _ = canonical_url_info(surl)
                        self._seg_to_pl[c_seg] = (pk, idx)

        is_non_video = is_audio_or_sub_path(c_var_path) or (c_var_path in self._non_video_variants)

        # Update total_video_segs metadata for video playlists
        with self._lock:
            vid = self._asset_to_video.get(asset_id)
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

        # 1. Check fast RAM prefetch buffer
        with self._ram_lock:
            ram_hit = self._ram_cache.get(c_path)
            if ram_hit is not None:
                self._ram_cache.move_to_end(c_path)
                return ram_hit[0], ram_hit[1], "RAM"

        # 2. Check persistent disk Watch Cache (even if currently at limit or toggled off,
        # previously saved parts can still play instantaneously if files exist on disk!)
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
        logger.info(f"StreamCache LRU evicted video={old_vid} (asset={old_aid}, freed {freed / (1024*1024):.1f} MB)")
        return freed > 0

    def save_segment(self, url: str, data: bytes, ctype: str) -> str:
        """
        Store a fetched segment into RAM cushion (always in Slow Wi-Fi) and onto disk
        if Watch Cache is enabled and within configured GB cap.
        Returns status tag: 'SAVED' | 'EXISTS' | 'LIMIT_REACHED' | 'DISABLED'.
        """
        if not data:
            return "DISABLED"
        self.sync_root_if_changed()
        asset_id, c_path, ext = canonical_url_info(url)
        self._put_ram(c_path, data, ctype or content_type_for_ext(ext))

        if not self.is_enabled():
            return "DISABLED"

        # Resolve parent variant info (for accurate audio/video detection and preferred height)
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

        # Prefix a_ vs v_ accurately using non-video detection
        seg_path = self._segment_path(c_path, force_non_video=is_non_video)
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
                self._dirty = True
                self._save_index_unlocked(force=False)
                return "SAVED"
            except Exception as exc:
                logger.warning(f"Failed writing segment cache {seg_path}: {exc}")
                return "DISABLED"

    # ------------------------------------------------------------------
    # Resilient Segment Fetch + Auto Token Refresh + Parallel Prefetch
    # ------------------------------------------------------------------

    def get_fresh_token_for_url(self, url: str, force_refresh: bool = False) -> Optional[str]:
        """Public helper to renew expired BunnyCDN tokens for any SNRT HLS variant or segment URL."""
        asset_id, _, _ = canonical_url_info(url)
        return self._get_fresh_token_for_asset(asset_id, force_refresh=force_refresh)

    def _get_fresh_token_for_asset(self, asset_id: str, force_refresh: bool = False) -> Optional[str]:
        """Re-sign /vod/SNRT/<asset_id>/playlist.m3u8 on the fly if BunnyCDN token expires mid-watch."""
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
        """Download a single HLS segment with resilient retries & automatic 403 token renewal."""
        asset_id, _, ext = canonical_url_info(url)
        clean_base = normalize_url_path(url.split("?", 1)[0])
        current_url = url

        # If we already refreshed a newer token for this asset, use it proactively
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
        4. Triggers background parallel look-ahead prefetch of upcoming segments!
        Returns (data, content_type, http_status, cache_header).
        """
        hit = self.get_cached_segment(url)
        if hit is not None:
            data, ctype, src = hit
            if trigger_prefetch:
                self.trigger_prefetch_ahead(url)
            return data, ctype, 200, f"HIT-{src}"

        _, c_path, _ = canonical_url_info(url)

        # Request coalescing: if prefetcher is already downloading this exact segment, wait for it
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
            with self._inflight_lock:
                self._inflight_results[c_path] = (data, ctype, status)
                if len(self._inflight_results) > 64:
                    # Keep coalescing result cache tiny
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
        """Prefetch next 2-3 segments in background so Slow Wi-Fi never stalls between chunks."""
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
    # Status, Episode Cache Badges & Clear
    # ------------------------------------------------------------------

    def get_video_status(self, video_id: str) -> Dict[str, Any]:
        self.sync_root_if_changed()
        with self._lock:
            meta = self._videos.get(str(video_id))
            if not meta:
                return {
                    "video_id": str(video_id),
                    "cached_segments": 0,
                    "total_segments": 0,
                    "percent": 0,
                    "cached_bytes": 0,
                    "preferred_height": 0,
                    "offline_ready": False,
                }
            c_segs = int(meta.get("cached_video_segs") or 0)
            t_segs = int(meta.get("total_video_segs") or 0)
            pct = min(100, int(round((c_segs / t_segs) * 100))) if (t_segs > 0 and c_segs > 0) else (100 if c_segs > 0 and t_segs == 0 else 0)
            has_master = self._manifest_master_path(str(video_id)).is_file()
            return {
                "video_id": str(video_id),
                "cached_segments": c_segs,
                "total_segments": t_segs,
                "percent": pct,
                "cached_bytes": int(meta.get("cached_bytes") or 0),
                "preferred_height": int(meta.get("preferred_height") or 0),
                "offline_ready": has_master and c_segs > 0,
            }

    def get_videos_status_map(self, video_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        return {str(vid): self.get_video_status(str(vid)) for vid in video_ids}

    def get_stats(self) -> Dict[str, Any]:
        self.sync_root_if_changed()
        with self._lock:
            limit = self.max_bytes()
            used = self._total_bytes
            pct = round(min(100.0, (used / limit) * 100.0), 1) if limit > 0 else 0.0
            videos_cached = sum(1 for m in self._videos.values() if (m.get("cached_bytes") or 0) > 0)
            return {
                "enabled": self.is_enabled(),
                "slow_wifi_mode": self.is_slow_wifi_mode(),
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
            logger.info(f"StreamCache cleared (freed {freed / (1024 * 1024):.1f} MB)")
            return freed

    def shutdown(self) -> None:
        self._shutdown = True
        with self._lock:
            self._save_index_unlocked(force=True)
        try:
            self._prefetch_pool.shutdown(wait=False, cancel_futures=True)
        except Exception:
            pass
