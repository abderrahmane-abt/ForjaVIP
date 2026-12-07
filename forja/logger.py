"""Dynamic rotating diagnostic logger for Forja Desktop (writes forja.log next to app/exe)."""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from .config import get_log_file_path

_INITIALIZED = False
_LOG_PATH: Optional[Path] = None


def configure_utf8_stdio() -> None:
    """Prevent Windows cp1252 UnicodeEncodeError on Arabic/French console output."""
    if sys.platform == "win32":
        for stream_name in ("stdout", "stderr"):
            stream = getattr(sys, stream_name, None)
            if stream is not None and hasattr(stream, "reconfigure"):
                try:
                    stream.reconfigure(encoding="utf-8", errors="replace")
                except Exception:
                    pass


def setup_logging(console: bool = False) -> Path:
    """Initialize rotating file handler at forja.log (5 MB x 3 backups)."""
    global _INITIALIZED, _LOG_PATH
    if _INITIALIZED and _LOG_PATH is not None:
        return _LOG_PATH

    configure_utf8_stdio()
    log_path = get_log_file_path()
    _LOG_PATH = log_path

    root = logging.getLogger("Forja")
    root.setLevel(logging.DEBUG)
    root.propagate = False

    fmt = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    try:
        fh = RotatingFileHandler(
            str(log_path),
            maxBytes=5 * 1024 * 1024,
            backupCount=3,
            encoding="utf-8",
        )
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(fmt)
        root.addHandler(fh)
    except Exception:
        pass

    if console:
        sh = logging.StreamHandler(sys.stdout)
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s", datefmt="%H:%M:%S"))
        root.addHandler(sh)

    _INITIALIZED = True
    return log_path


def get_logger(name: str = "Forja") -> logging.Logger:
    if not _INITIALIZED:
        setup_logging(console=False)
    if not name.startswith("Forja"):
        name = f"Forja.{name}"
    return logging.getLogger(name)


def log_file_path() -> Path:
    if _LOG_PATH is None:
        return setup_logging(console=False)
    return _LOG_PATH
