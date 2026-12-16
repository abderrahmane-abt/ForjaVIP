"""Configuration, paths, cache directories, and FFmpeg discovery for Forja Desktop."""

from __future__ import annotations

import json
import os
import shutil
import sys
import threading
from pathlib import Path
from typing import Any, Dict

APP_DIR_NAME = ".forja-desktop"
CONFIG_DIR = Path.home() / APP_DIR_NAME
CONFIG_FILE = CONFIG_DIR / "config.json"
HISTORY_FILE = CONFIG_DIR / "history.json"
IMAGE_CACHE_DIR = CONFIG_DIR / "cache" / "images"
THUMBS_CACHE_DIR = CONFIG_DIR / "cache" / "thumbs"


def default_download_dir() -> str:
    downloads = Path.home() / "Downloads" / "Forja"
    return str(downloads)


def default_stream_cache_dir() -> str:
    return str(CONFIG_DIR / "stream_cache")


DEFAULT_CONFIG: Dict[str, Any] = {
    "download_dir": default_download_dir(),
    "ui_lang": "ar",          # "ar", "fr", "en"
    "catalog_lang": "ar",     # "ar" or "fr"
    "default_quality": "best",  # "best", "1080", "720", "360", "180"
    "segment_workers": 8,
    "max_concurrent_downloads": 2,
    "subtitle_lang": "none",  # "none", "ar", "fr", "en", "tzm", "all"
    "embed_subtitles": True,
    "save_subtitle_file": True,
    "organize_by_show": True,
    "use_image_proxy": True,
    # Smart Watch Cache & Slow Wi-Fi Mode (v2.1+)
    "stream_cache_enabled": False,
    "stream_cache_dir": default_stream_cache_dir(),
    "stream_cache_max_gb": 10.0,
    "stream_cache_policy": "stop",  # "stop" | "auto_evict"
    "stream_cache_auto_complete": True,
    "stream_cache_auto_complete_pct": 85,
    "slow_wifi_mode": False,
}


def get_resource_path(relative_path: str) -> Path:
    """Resolve resource path both in dev mode and inside a PyInstaller bundle."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / relative_path


def get_app_base_dir() -> Path:
    """Return directory containing the executable (frozen) or repository root (dev)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def get_log_file_path() -> Path:
    """Place dynamic forja.log next to the executable (or fall back to ~/.forja-desktop)."""
    preferred = get_app_base_dir() / "forja.log"
    try:
        preferred.parent.mkdir(parents=True, exist_ok=True)
        with open(preferred, "a", encoding="utf-8"):
            pass
        return preferred
    except Exception:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        return CONFIG_DIR / "forja.log"


def find_ffmpeg() -> str | None:
    """Locate ffmpeg binary (bundled -> system PATH -> imageio-ffmpeg)."""
    exe_name = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
    candidates = [
        get_resource_path(exe_name),
        get_resource_path(f"bin/{exe_name}"),
        Path(__file__).resolve().parent.parent / "bin" / exe_name,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)

    # 2. System PATH
    found = shutil.which("ffmpeg")
    if found:
        return found

    # 3. imageio-ffmpeg wheel (used for standalone Windows .exe builds)
    try:
        import imageio_ffmpeg  # type: ignore

        path = imageio_ffmpeg.get_ffmpeg_exe()
        if path and os.path.isfile(path):
            return path
    except Exception:
        pass

    return None


class ConfigManager:
    """Thread-safe persistent configuration manager."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._config: Dict[str, Any] = dict(DEFAULT_CONFIG)
        self.load()

    def load(self) -> Dict[str, Any]:
        with self._lock:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            IMAGE_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            THUMBS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            if CONFIG_FILE.is_file():
                try:
                    data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
                    if isinstance(data, dict):
                        merged = dict(DEFAULT_CONFIG)
                        merged.update(data)
                        self._config = merged
                except Exception:
                    self._config = dict(DEFAULT_CONFIG)
            else:
                self._save_unlocked()
            # Ensure download directory exists
            try:
                Path(self._config["download_dir"]).mkdir(parents=True, exist_ok=True)
            except Exception:
                self._config["download_dir"] = default_download_dir()
                Path(self._config["download_dir"]).mkdir(parents=True, exist_ok=True)
            return dict(self._config)

    def _save_unlocked(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(
            json.dumps(self._config, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def get_all(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self._config)

    def get(self, key: str, default: Any = None) -> Any:
        with self._lock:
            return self._config.get(key, default)

    def update(self, patch: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            for key, value in patch.items():
                if key not in DEFAULT_CONFIG:
                    continue
                if key == "segment_workers":
                    value = max(1, min(16, int(value)))
                elif key == "max_concurrent_downloads":
                    value = max(1, min(4, int(value)))
                elif key == "download_dir" and isinstance(value, str) and value.strip():
                    expanded = str(Path(value).expanduser())
                    Path(expanded).mkdir(parents=True, exist_ok=True)
                    value = expanded
                elif key == "stream_cache_dir" and isinstance(value, str) and value.strip():
                    expanded = str(Path(value).expanduser())
                    Path(expanded).mkdir(parents=True, exist_ok=True)
                    value = expanded
                elif key == "stream_cache_max_gb":
                    try:
                        value = round(max(0.5, min(500.0, float(value))), 2)
                    except (ValueError, TypeError):
                        value = 10.0
                elif key == "stream_cache_policy":
                    val = str(value or "stop").strip().lower()
                    value = val if val in ("stop", "auto_evict") else "stop"
                elif key == "stream_cache_auto_complete_pct":
                    try:
                        value = max(50, min(99, int(value)))
                    except (ValueError, TypeError):
                        value = 85
                elif key in (
                    "embed_subtitles",
                    "save_subtitle_file",
                    "organize_by_show",
                    "use_image_proxy",
                    "stream_cache_enabled",
                    "stream_cache_auto_complete",
                    "slow_wifi_mode",
                ):
                    value = bool(value)
                self._config[key] = value
            self._save_unlocked()
            return dict(self._config)

    def reset_advanced(self) -> Dict[str, Any]:
        """Restore safe recommended advanced defaults while keeping user folders, watch cache & language."""
        with self._lock:
            keep_keys = (
                "download_dir",
                "ui_lang",
                "catalog_lang",
                "stream_cache_enabled",
                "stream_cache_dir",
                "stream_cache_max_gb",
                "stream_cache_auto_complete",
                "slow_wifi_mode",
            )
            preserved = {k: self._config.get(k, DEFAULT_CONFIG[k]) for k in keep_keys}
            self._config = dict(DEFAULT_CONFIG)
            self._config.update(preserved)
            self._save_unlocked()
            return dict(self._config)
