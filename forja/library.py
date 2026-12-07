"""Offline Media Library scanner, thumbnail cache, and SRT->VTT subtitle helper."""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import ConfigManager, THUMBS_CACHE_DIR, find_ffmpeg
from .downloader import DownloadManager
from .logger import get_logger

logger = get_logger("Forja.Library")

VIDEO_EXTS = {".mp4", ".mkv", ".webm"}


def srt_to_vtt(srt_text: str) -> str:
    """Convert SubRip (.srt) subtitle file into WebVTT for HTML5 <track> playback."""
    text = srt_text.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")
    # Convert 00:01:23,456 --> 00:01:25,789 to 00:01:23.456 --> 00:01:25.789
    converted = re.sub(
        r"(\d{2}:\d{2}:\d{2}),(\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}),(\d{3})",
        r"\1.\2 --> \3.\4",
        text,
    )
    return "WEBVTT\n\n" + converted.strip() + "\n"


def _item_id_for(rel_posix: str) -> str:
    return hashlib.sha1(rel_posix.encode("utf-8")).hexdigest()[:16]


class OfflineLibrary:
    """Scans download_dir recursively for downloaded videos and provides safe streaming metadata."""

    def __init__(self, config: ConfigManager, downloads: DownloadManager) -> None:
        self.config = config
        self.downloads = downloads
        self._lock = threading.Lock()
        self._index: Dict[str, Dict[str, Any]] = {}

    def _download_root(self) -> Path:
        raw = str(self.config.get("download_dir") or "")
        return Path(raw).expanduser().resolve()

    def _extract_thumb_if_needed(self, item_id: str, video_path: Path) -> Optional[Path]:
        THUMBS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        thumb_path = THUMBS_CACHE_DIR / f"{item_id}.jpg"
        if thumb_path.is_file() and thumb_path.stat().st_size > 0:
            return thumb_path

        ffmpeg_bin = find_ffmpeg()
        if not ffmpeg_bin:
            return None

        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        for seek in ("00:01:00", "00:00:10", "00:00:02"):
            try:
                proc = subprocess.run(
                    [
                        ffmpeg_bin,
                        "-y",
                        "-hide_banner",
                        "-loglevel",
                        "error",
                        "-ss",
                        seek,
                        "-i",
                        str(video_path),
                        "-vframes",
                        "1",
                        "-vf",
                        "scale=480:-1",
                        "-q:v",
                        "4",
                        str(thumb_path),
                    ],
                    capture_output=True,
                    timeout=8,
                    creationflags=creationflags,
                )
                if proc.returncode == 0 and thumb_path.is_file() and thumb_path.stat().st_size > 0:
                    return thumb_path
            except Exception:
                continue
        return None

    def scan(self, generate_thumbs: bool = False) -> List[Dict[str, Any]]:
        """Recursively scan download_dir and enrich entries using DownloadManager history."""
        root = self._download_root()
        if not root.exists():
            return []

        # Map resolved file paths from download history for instant rich metadata
        history_by_path: Dict[str, Dict[str, Any]] = {}
        for task in self.downloads.list_tasks():
            out_p = task.get("output_path")
            if out_p:
                try:
                    history_by_path[str(Path(out_p).resolve()).lower()] = task
                except Exception:
                    pass

        items: List[Dict[str, Any]] = []
        new_index: Dict[str, Dict[str, Any]] = {}

        try:
            for path in root.rglob("*"):
                if not path.is_file():
                    continue
                if path.suffix.lower() not in VIDEO_EXTS:
                    continue
                # Skip temporary segment directories
                if any(part.startswith(".forja_tmp_") for part in path.parts):
                    continue

                try:
                    resolved = path.resolve()
                    rel = resolved.relative_to(root)
                    rel_posix = rel.as_posix()
                    stat = resolved.stat()
                    if stat.st_size <= 0:
                        continue
                except Exception:
                    continue

                item_id = _item_id_for(rel_posix)
                hist = history_by_path.get(str(resolved).lower()) or {}

                # Infer show / season from folder hierarchy if not in history
                parts = rel.parts
                show_name = hist.get("show_name") or ""
                season_label = ""
                if not show_name and len(parts) >= 3:
                    show_name = parts[0]
                    season_label = parts[1]
                elif not show_name and len(parts) == 2:
                    show_name = parts[0]
                elif hist.get("season_number"):
                    season_label = f"Saison {int(hist['season_number']):02d}"

                title = hist.get("title") or path.stem
                display_title = (
                    f"S{int(hist['season_number']):02d}E{int(hist['episode_number']):02d} - {title}"
                    if hist.get("show_name") and hist.get("season_number")
                    else path.stem
                )

                # Discover sidecar .srt files next to the video
                subtitles: List[Dict[str, str]] = []
                stem_prefix = path.stem + "."
                try:
                    for sib in path.parent.iterdir():
                        if sib.is_file() and sib.suffix.lower() == ".srt" and sib.name.startswith(stem_prefix):
                            mid = sib.name[len(stem_prefix) : -4].strip(".") or "sub"
                            subtitles.append(
                                {
                                    "lang": mid.lower(),
                                    "label": mid.upper(),
                                    "path": str(sib.resolve()),
                                    "url": f"/api/library/subtitle/{item_id}/{len(subtitles)}",
                                }
                            )
                except Exception:
                    pass

                # Check cached frame thumbnail or remote original thumbnail from history
                cached_thumb = THUMBS_CACHE_DIR / f"{item_id}.jpg"
                has_local_thumb = cached_thumb.is_file() and cached_thumb.stat().st_size > 0
                if not has_local_thumb and generate_thumbs:
                    has_local_thumb = self._extract_thumb_if_needed(item_id, resolved) is not None

                remote_thumb = hist.get("thumb") or ""
                thumb_url = (
                    f"/api/library/thumb/{item_id}"
                    if has_local_thumb
                    else (remote_thumb if remote_thumb else f"/api/library/thumb/{item_id}")
                )

                entry = {
                    "id": item_id,
                    "title": display_title,
                    "raw_title": title,
                    "show_name": show_name,
                    "season_label": season_label,
                    "season_number": int(hist.get("season_number") or 0),
                    "episode_number": int(hist.get("episode_number") or 0),
                    "quality": hist.get("selected_quality") or "",
                    "slug": hist.get("slug") or "",
                    "filename": path.name,
                    "rel_path": rel_posix,
                    "path": str(resolved),
                    "size_bytes": stat.st_size,
                    "size_mb": round(stat.st_size / (1024 * 1024), 1),
                    "modified": stat.st_mtime,
                    "thumb": thumb_url,
                    "remote_thumb": remote_thumb,
                    "video_url": f"/api/library/video/{item_id}",
                    "subtitles": [
                        {"lang": s["lang"], "label": s["label"], "url": s["url"]}
                        for s in subtitles
                    ],
                }
                items.append(entry)
                new_index[item_id] = {
                    "path": resolved,
                    "subtitles": subtitles,
                    "remote_thumb": remote_thumb,
                }
        except Exception as exc:
            logger.error(f"Offline library scan failed: {exc}")

        items.sort(key=lambda x: x["modified"], reverse=True)
        with self._lock:
            self._index = new_index
        return items

    def get_entry(self, item_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            entry = self._index.get(item_id)
        if entry is None:
            self.scan(generate_thumbs=False)
            with self._lock:
                entry = self._index.get(item_id)
        return entry

    def get_or_create_thumb(self, item_id: str) -> Optional[Path]:
        entry = self.get_entry(item_id)
        if not entry:
            return None
        video_path: Path = entry["path"]
        if not video_path.is_file():
            return None
        return self._extract_thumb_if_needed(item_id, video_path)

    def delete_item(self, item_id: str) -> bool:
        entry = self.get_entry(item_id)
        if not entry:
            return False
        root = self._download_root()
        video_path: Path = entry["path"]
        try:
            resolved = video_path.resolve()
            # Safety guard: ensure target is inside download_dir
            resolved.relative_to(root)
            if resolved.is_file():
                os.remove(resolved)
                logger.info(f"Deleted offline video: {resolved}")
            # Remove sidecar .srt files
            for sub in entry.get("subtitles", []):
                sp = Path(sub["path"])
                if sp.is_file():
                    sp.unlink(missing_ok=True)
            # Remove cached thumbnail
            thumb = THUMBS_CACHE_DIR / f"{item_id}.jpg"
            if thumb.is_file():
                thumb.unlink(missing_ok=True)
            # Clean empty show/season subdirectories up to root
            parent = resolved.parent
            while parent != root and parent.exists():
                try:
                    parent.rmdir()
                    parent = parent.parent
                except OSError:
                    break
            with self._lock:
                self._index.pop(item_id, None)
            return True
        except Exception as exc:
            logger.error(f"Failed deleting library item {item_id}: {exc}")
            return False
