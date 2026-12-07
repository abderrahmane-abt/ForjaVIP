#!/usr/bin/env python3
"""Forja Desktop v2.0 - Main application entry point (Desktop Window / Browser / Web Server)."""

from __future__ import annotations

import argparse
import os
import shutil
import signal
import subprocess
import sys
import threading
import webbrowser
from typing import Optional

from forja import __app_name__, __version__
from forja.logger import get_logger, setup_logging
from forja.server import ForjaAppServer


def _open_app_browser(url: str) -> Optional[subprocess.Popen]:
    """Open the local app in a dedicated chromeless browser window when available."""
    for browser in ("msedge", "google-chrome", "chrome", "chromium", "chromium-browser", "brave-browser"):
        exe = shutil.which(browser)
        if exe:
            try:
                return subprocess.Popen(
                    [exe, f"--app={url}", "--window-size=1360,860"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except Exception:
                pass
    webbrowser.open(url)
    return None


def _wait_for_exit(browser_proc: Optional[subprocess.Popen] = None) -> None:
    """Wait cleanly without failing on windowed executables that have no sys.stdin."""
    try:
        if browser_proc is not None:
            browser_proc.wait()
            return
        if hasattr(signal, "pause"):
            signal.pause()
        elif sys.stdin is not None and getattr(sys.stdin, "isatty", lambda: False)():
            input("Press Enter to exit...\n")
        else:
            threading.Event().wait()
    except (KeyboardInterrupt, EOFError, RuntimeError):
        pass


def main() -> int:
    parser = argparse.ArgumentParser(description=f"{__app_name__} v{__version__}")
    parser.add_argument("--browser", action="store_true", help="Open UI in browser instead of native webview")
    parser.add_argument("--server-only", action="store_true", help="Run local server without opening a window")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Bind address (use 0.0.0.0 for public server)")
    parser.add_argument("--port", type=int, default=0, help="Local HTTP port (0 = auto)")
    args = parser.parse_args()

    log_path = setup_logging(console=(args.server_only or args.browser))
    logger = get_logger("Forja.Main")
    logger.info("=" * 60)
    logger.info(f"Launching {__app_name__} v{__version__} (log={log_path})")
    logger.info("=" * 60)

    window_holder: dict = {"window": None}

    def pick_folder(initial_dir: str) -> Optional[str]:
        win = window_holder.get("window")
        if win is not None:
            try:
                import webview  # type: ignore

                dialog_type = getattr(webview, "FileDialog", None)
                mode = dialog_type.FOLDER if dialog_type else webview.FOLDER_DIALOG
                res = win.create_file_dialog(mode, directory=initial_dir)
                if res and len(res) > 0:
                    return str(res[0])
                return None
            except Exception:
                return None
        return None

    server = ForjaAppServer(
        host=args.host,
        port=args.port,
        folder_picker=None if (args.browser or args.server_only) else pick_folder,
    )

    def handle_sig(*_a) -> None:
        server.downloads.shutdown()
        os._exit(0)

    signal.signal(signal.SIGINT, handle_sig)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, handle_sig)

    if args.server_only:
        print(f"{__app_name__} v{__version__} listening on {server.url}", flush=True)
        try:
            server.serve_forever()
        finally:
            server.stop()
        return 0

    server.start_background()

    if args.browser:
        print(f"{__app_name__} v{__version__} running at {server.url}", flush=True)
        proc = _open_app_browser(server.url)
        try:
            _wait_for_exit(proc)
        finally:
            server.stop()
        return 0

    # Launch native desktop window via pywebview (Edge WebView2 on Windows, WebKit2 on Linux, WKWebView on macOS)
    try:
        import webview  # type: ignore

        if sys.platform.startswith("linux"):
            if "WEBKIT_DISABLE_DMABUF_RENDERER" not in os.environ:
                os.environ["WEBKIT_DISABLE_DMABUF_RENDERER"] = "1"
            try:
                import gi  # type: ignore

                gi.require_version("Gtk", "3.0")
                from gi.repository import GLib, Gtk  # type: ignore

                GLib.set_prgname(__app_name__)
                GLib.set_application_name(__app_name__)
                settings = Gtk.Settings.get_default()
                if settings is not None:
                    settings.set_property("gtk-application-prefer-dark-theme", True)
            except Exception:
                pass

        win = webview.create_window(
            title=f"{__app_name__}",
            url=server.url,
            width=1360,
            height=860,
            min_size=(960, 620),
            background_color="#06040b",
            text_select=True,
        )
        window_holder["window"] = win
        webview.start(debug=False)
    except Exception as exc:
        logger.warning(f"Native window unavailable ({exc}), falling back to browser mode")
        if sys.stderr is not None:
            print(f"Native window unavailable ({exc}), falling back to browser mode...", file=sys.stderr)
        proc = _open_app_browser(server.url)
        _wait_for_exit(proc)
    finally:
        server.stop()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
