"""Unified HTTP + SSE + Live HLS Proxy + Image Cache + Offline Library Server for Forja Desktop."""

from __future__ import annotations

import hashlib
import json
import mimetypes
import os
import platform
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Dict, Optional
from urllib.parse import parse_qs, quote, unquote, urljoin, urlparse

from . import __version__
from .api import ForjaAPI, append_query, normalize_url_path
from .config import ConfigManager, IMAGE_CACHE_DIR, find_ffmpeg, get_resource_path
from .downloader import DownloadManager, _select_variant, open_path_in_os, sanitize_filename
from .library import OfflineLibrary, srt_to_vtt
from .logger import get_logger, log_file_path
from .stream_cache import StreamCacheManager, canonical_url_info

logger = get_logger("Forja.Server")

mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")
mimetypes.add_type("image/webp", ".webp")

ALLOWED_PROXY_SUFFIXES = (
    "forja.ma",
    "snrt.ma",
    "easybroadcast.fr",
    "easybroadcast.io",
    "b-cdn.net",
    "bunnycdn.com",
)

FALLBACK_POSTER_SVG = (
    b'<svg xmlns="http://www.w3.org/2000/svg" width="320" height="480" viewBox="0 0 320 480">'
    b'<defs><linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">'
    b'<stop offset="0%" stop-color="#170f28"/><stop offset="100%" stop-color="#06040b"/>'
    b'</linearGradient></defs><rect width="320" height="480" fill="url(#bg)"/>'
    b'<circle cx="160" cy="215" r="42" fill="none" stroke="#b814f5" stroke-width="3" opacity="0.55"/>'
    b'<polygon points="150,198 182,215 150,232" fill="#d633ff"/>'
    b'<text x="160" y="292" fill="#b6a8d0" font-family="sans-serif" font-size="15" font-weight="700" '
    b'letter-spacing="3" text-anchor="middle">FORJA</text></svg>'
)


def _is_allowed_proxy_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False
        host = (parsed.hostname or "").lower()
        return any(host == s or host.endswith("." + s) for s in ALLOWED_PROXY_SUFFIXES)
    except Exception:
        return False


def _fallback_folder_dialog(initial_dir: str) -> Optional[str]:
    """OS folder picker fallback when running outside a pywebview native window."""
    if os.name == "nt":
        try:
            ps_script = (
                "Add-Type -AssemblyName System.Windows.Forms; "
                "$f = New-Object System.Windows.Forms.FolderBrowserDialog; "
                "$f.Description = 'Choose Forja Download Folder'; "
                f"$f.SelectedPath = '{initial_dir.replace(chr(39), chr(39)*2)}'; "
                "if ($f.ShowDialog() -eq 'OK') { Write-Output $f.SelectedPath }"
            )
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            proc = subprocess.run(
                ["powershell", "-NoProfile", "-STA", "-Command", ps_script],
                capture_output=True,
                text=True,
                timeout=120,
                creationflags=creationflags,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                return proc.stdout.strip()
        except Exception:
            pass
    if shutil.which("zenity"):
        try:
            proc = subprocess.run(
                [
                    "zenity",
                    "--file-selection",
                    "--directory",
                    f"--filename={initial_dir.rstrip('/')}/",
                    "--title=Choose Download Folder",
                ],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                return proc.stdout.strip()
        except Exception:
            pass
    if shutil.which("kdialog"):
        try:
            proc = subprocess.run(
                ["kdialog", "--getexistingdirectory", initial_dir],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                return proc.stdout.strip()
        except Exception:
            pass
    return None


class ForjaAppServer:
    """Binds a ThreadingHTTPServer serving the Cinema UI, JSON/SSE API, HLS proxy, image cache & offline library."""

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 0,
        folder_picker: Optional[Callable[[str], Optional[str]]] = None,
    ) -> None:
        self.config = ConfigManager()
        self.api = ForjaAPI()
        self.web_mode = os.environ.get("FORJA_WEB_MODE", "").lower() in ("1", "true", "yes")
        self.stream_cache = StreamCacheManager(self.api, self.config, web_mode=self.web_mode)
        self.downloads = DownloadManager(self.api, self.config)
        self.stream_cache.set_event_callback(lambda ev, payload: self.downloads._emit(ev, payload))
        self.library = OfflineLibrary(self.config, self.downloads)
        self.web_dir = get_resource_path("web").resolve()
        self.folder_picker = folder_picker
        self.cors_origin = os.environ.get("FORJA_CORS_ORIGIN", "").strip()
        self._shutdown_event = threading.Event()
        self._img_lock = threading.Lock()
        IMAGE_CACHE_DIR.mkdir(parents=True, exist_ok=True)

        server_ref = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format: str, *args: Any) -> None:
                return

            def _add_cors_headers(self) -> None:
                if server_ref.cors_origin:
                    self.send_header("Access-Control-Allow-Origin", server_ref.cors_origin)
                    self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, HEAD, OPTIONS")
                    self.send_header("Access-Control-Allow-Headers", "Content-Type, Range")
                    self.send_header(
                        "Access-Control-Expose-Headers",
                        "Content-Length, Content-Range, Accept-Ranges, X-Forja-Cache, X-Forja-Cached-Height, X-Forja-Cached-Percent",
                    )

            def do_OPTIONS(self) -> None:
                self.send_response(HTTPStatus.NO_CONTENT)
                self._add_cors_headers()
                self.end_headers()

            def _send_json(self, status: int, payload: Any) -> None:
                body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                try:
                    self.send_response(status)
                    self._add_cors_headers()
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    self.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass

            def _send_bytes(
                self,
                status: int,
                data: bytes,
                content_type: str,
                cache_control: str = "no-store",
                extra_headers: Optional[Dict[str, str]] = None,
            ) -> None:
                try:
                    self.send_response(status)
                    self._add_cors_headers()
                    self.send_header("Content-Type", content_type)
                    self.send_header("Content-Length", str(len(data)))
                    self.send_header("Cache-Control", cache_control)
                    if extra_headers:
                        for hk, hv in extra_headers.items():
                            self.send_header(hk, hv)
                    self.end_headers()
                    self.wfile.write(data)
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass

            def _read_json(self) -> Dict[str, Any]:
                length = int(self.headers.get("Content-Length", "0") or "0")
                if length <= 0:
                    return {}
                raw = self.rfile.read(length)
                data = json.loads(raw.decode("utf-8"))
                return data if isinstance(data, dict) else {}

            def _serve_static(self, rel_path: str) -> None:
                clean = rel_path.lstrip("/") or "index.html"
                candidate = (server_ref.web_dir / clean).resolve()
                if not str(candidate).startswith(str(server_ref.web_dir)) or not candidate.is_file():
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
                    return
                ctype, _ = mimetypes.guess_type(str(candidate))
                data = candidate.read_bytes()
                is_text = (ctype or "").startswith(("text/", "application/javascript", "image/svg"))
                content_type = f"{ctype}; charset=utf-8" if (ctype and is_text) else (ctype or "application/octet-stream")
                cache = "public, max-age=86400" if candidate.name == "hls.min.js" else "no-cache"
                self._send_bytes(HTTPStatus.OK, data, content_type, cache_control=cache)

            def _serve_file_ranged(self, file_path: Path, content_type: str, head_only: bool = False) -> None:
                """Stream a local file with full HTTP 206 Partial Content Range support for instant video seeking."""
                if not file_path.is_file():
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "File not found"})
                    return

                file_size = file_path.stat().st_size
                range_header = self.headers.get("Range")
                start = 0
                end = file_size - 1
                status = HTTPStatus.OK

                if range_header and range_header.startswith("bytes="):
                    try:
                        spec = range_header[6:].split(",", 1)[0].strip()
                        parts = spec.split("-", 1)
                        if parts[0]:
                            start = int(parts[0])
                            if parts[1]:
                                end = min(int(parts[1]), file_size - 1)
                        elif parts[1]:
                            suffix = int(parts[1])
                            start = max(0, file_size - suffix)
                        if start < 0 or start > end or start >= file_size:
                            self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                            self.send_header("Content-Range", f"bytes */{file_size}")
                            self.end_headers()
                            return
                        status = HTTPStatus.PARTIAL_CONTENT
                    except ValueError:
                        start, end, status = 0, file_size - 1, HTTPStatus.OK

                content_len = end - start + 1
                try:
                    self.send_response(status)
                    self._add_cors_headers()
                    self.send_header("Content-Type", content_type)
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Content-Length", str(content_len))
                    if status == HTTPStatus.PARTIAL_CONTENT:
                        self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
                    self.send_header("Cache-Control", "no-cache")
                    self.end_headers()
                    if head_only:
                        return

                    with open(file_path, "rb") as fp:
                        fp.seek(start)
                        remaining = content_len
                        while remaining > 0:
                            chunk = fp.read(min(131072, remaining))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            remaining -= len(chunk)
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass

            def _serve_sse(self) -> None:
                self.send_response(HTTPStatus.OK)
                self._add_cors_headers()
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "keep-alive")
                self.end_headers()

                sub = server_ref.downloads.subscribe()
                try:
                    init_payload = {
                        "tasks": server_ref.downloads.list_tasks(),
                        "summary": server_ref.downloads.get_summary(),
                    }
                    self.wfile.write(
                        f"event: init\ndata: {json.dumps(init_payload, ensure_ascii=False)}\n\n".encode("utf-8")
                    )
                    self.wfile.flush()

                    while not server_ref._shutdown_event.is_set():
                        try:
                            msg = sub.get(timeout=15.0)
                            ev = msg["event"]
                            data = json.dumps(msg["data"], ensure_ascii=False)
                            self.wfile.write(f"event: {ev}\ndata: {data}\n\n".encode("utf-8"))
                            self.wfile.flush()
                        except queue.Empty:
                            self.wfile.write(b": ping\n\n")
                            self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass
                finally:
                    server_ref.downloads.unsubscribe(sub)

            def _serve_image_proxy(self, target_url: str) -> None:
                """Cache Forja CDN covers locally on disk to prevent 403s and accelerate slow Wi-Fi loads."""
                if not target_url or not _is_allowed_proxy_url(target_url):
                    self._send_bytes(HTTPStatus.OK, FALLBACK_POSTER_SVG, "image/svg+xml", "public, max-age=3600")
                    return

                url_hash = hashlib.sha1(target_url.encode("utf-8")).hexdigest()[:24]
                low = target_url.lower().split("?", 1)[0]
                if low.endswith(".png"):
                    ext, ctype = ".png", "image/png"
                elif low.endswith(".webp"):
                    ext, ctype = ".webp", "image/webp"
                else:
                    ext, ctype = ".jpg", "image/jpeg"

                cached_path = IMAGE_CACHE_DIR / f"{url_hash}{ext}"
                if cached_path.is_file() and cached_path.stat().st_size > 0:
                    self._send_bytes(HTTPStatus.OK, cached_path.read_bytes(), ctype, "public, max-age=604800")
                    return

                try:
                    resp = server_ref.api.session.get(target_url, timeout=(6, 14))
                    if resp.status_code == 200 and resp.content:
                        actual_ctype = resp.headers.get("Content-Type", ctype).split(";", 1)[0].strip()
                        if not server_ref.web_mode:
                            try:
                                IMAGE_CACHE_DIR.mkdir(parents=True, exist_ok=True)
                                tmp = cached_path.with_suffix(ext + ".tmp")
                                tmp.write_bytes(resp.content)
                                os.replace(tmp, cached_path)
                            except Exception:
                                pass
                        self._send_bytes(HTTPStatus.OK, resp.content, actual_ctype or ctype, "public, max-age=604800")
                        return
                    logger.warning(f"Image proxy HTTP {resp.status_code} for {target_url}")
                except Exception as exc:
                    logger.warning(f"Image proxy error for {target_url}: {exc}")

                self._send_bytes(HTTPStatus.OK, FALLBACK_POSTER_SVG, "image/svg+xml", "no-store")

            def _serve_hls_master(self, video_id: str, stream_url: Optional[str]) -> None:
                """Sign a Forja stream (episode, movie, or trailer), register Watch Cache metadata, and rewrite master playlist."""
                if not video_id and not stream_url:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Missing video_id or stream_url"})
                    return

                cache_vid = str(video_id or "").strip()
                if (not cache_vid or cache_vid == "trailer") and stream_url:
                    aid, _, _ = canonical_url_info(stream_url)
                    if aid != "misc":
                        cache_vid = aid
                if not cache_vid:
                    cache_vid = "trailer"

                master_source = "LIVE"
                try:
                    info = server_ref.api.resolve_stream(video_id or "trailer", stream_url)
                    raw_base = info["raw_url"]
                    token_query = info.get("token_query") or ""
                    master_text = info.get("master_text") or ""
                    server_ref.stream_cache.register_master(
                        cache_vid,
                        raw_base,
                        master_text,
                        info.get("variants") or [],
                        info.get("audio_tracks") or [],
                        info.get("subtitle_tracks") or [],
                    )
                except Exception as exc:
                    # Prefer synthesized cross-quality offline master so mixed-ABR episodes play glitch-free offline!
                    synth_master = server_ref.stream_cache.build_offline_master(cache_vid, allow_online_gaps=False)
                    if synth_master:
                        logger.info(f"Serving synthesized offline HLS master for video_id={cache_vid}: {exc}")
                        v_stat = server_ref.stream_cache.get_video_status(cache_vid)
                        self._send_bytes(
                            HTTPStatus.OK,
                            synth_master.encode("utf-8"),
                            "application/vnd.apple.mpegurl; charset=utf-8",
                            extra_headers={
                                "X-Forja-Cache": "CACHE-OFFLINE",
                                "X-Forja-Cached-Height": str(v_stat.get("preferred_height") or 0),
                                "X-Forja-Cached-Percent": str(v_stat.get("percent") or 0),
                            },
                        )
                        return
                    cached = server_ref.stream_cache.get_cached_master(cache_vid)
                    if not cached and stream_url:
                        aid, _, _ = canonical_url_info(stream_url)
                        if aid != "misc":
                            cached = server_ref.stream_cache.get_cached_master(aid)
                    if not cached:
                        raise exc
                    logger.info(f"Serving cached offline master playlist for video_id={cache_vid}: {exc}")
                    raw_base = cached["raw_base"]
                    master_text = cached["master_text"]
                    token_query = ""
                    master_source = "CACHE-OFFLINE"

                v_stat = server_ref.stream_cache.get_video_status(cache_vid)
                extra_hdrs = {
                    "X-Forja-Cache": master_source,
                    "X-Forja-Cached-Height": str(v_stat.get("preferred_height") or 0),
                    "X-Forja-Cached-Percent": str(v_stat.get("percent") or 0),
                }

                # If upstream returned a media playlist directly (not a master playlist), rewrite segments directly
                if "#EXTINF:" in master_text and "#EXT-X-STREAM-INF:" not in master_text:
                    rewritten, seg_urls = self._rewrite_media_playlist(master_text, raw_base, token_query)
                    server_ref.stream_cache.register_variant_playlist(raw_base, master_text, seg_urls)
                    self._send_bytes(
                        HTTPStatus.OK,
                        rewritten.encode("utf-8"),
                        "application/vnd.apple.mpegurl; charset=utf-8",
                        extra_headers=extra_hdrs,
                    )
                    return

                rewritten_lines = []
                for line in master_text.splitlines():
                    stripped = line.strip()
                    if stripped and not stripped.startswith("#"):
                        abs_url = append_query(urljoin(raw_base, stripped), token_query)
                        rewritten_lines.append(f"/api/hls/variant?url={quote(abs_url, safe='')}")
                    elif stripped.startswith("#EXT-X-MEDIA") and 'URI="' in stripped:
                        def repl_media(m: re.Match) -> str:
                            abs_u = append_query(urljoin(raw_base, m.group(1)), token_query)
                            return f'URI="/api/hls/variant?url={quote(abs_u, safe="")}"'
                        rewritten_lines.append(re.sub(r'URI="([^"]+)"', repl_media, stripped))
                    else:
                        rewritten_lines.append(line)

                body = "\n".join(rewritten_lines).encode("utf-8")
                self._send_bytes(
                    HTTPStatus.OK,
                    body,
                    "application/vnd.apple.mpegurl; charset=utf-8",
                    extra_headers=extra_hdrs,
                )

            @staticmethod
            def _rewrite_media_playlist(content: str, playlist_url: str, token_query: str) -> tuple[str, list[str]]:
                clean_base = normalize_url_path(playlist_url.split("?", 1)[0])
                out: list[str] = []
                seg_urls: list[str] = []
                for line in content.splitlines():
                    stripped = line.strip()
                    if stripped and not stripped.startswith("#"):
                        abs_u = append_query(urljoin(clean_base, stripped), token_query)
                        seg_urls.append(abs_u)
                        out.append(f"/api/hls/segment?url={quote(abs_u, safe='')}")
                    elif (stripped.startswith("#EXT-X-MAP") or stripped.startswith("#EXT-X-KEY")) and 'URI="' in stripped:
                        def repl_uri(m: re.Match) -> str:
                            abs_u = append_query(urljoin(clean_base, m.group(1)), token_query)
                            return f'URI="/api/hls/segment?url={quote(abs_u, safe="")}"'
                        out.append(re.sub(r'URI="([^"]+)"', repl_uri, stripped))
                    else:
                        out.append(line)
                return "\n".join(out), seg_urls

            def _serve_hls_variant(self, target_url: str) -> None:
                if not target_url or not _is_allowed_proxy_url(target_url):
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid HLS variant URL"})
                    return

                clean_base = normalize_url_path(target_url.split("?", 1)[0])
                fetch_url = target_url
                playlist_text: Optional[str] = None
                cache_tag = "LIVE"
                last_status = 502

                for attempt in range(3):
                    try:
                        resp = server_ref.api.session.get(fetch_url, timeout=(8, 18))
                        last_status = resp.status_code
                        if resp.status_code == 200 and resp.text:
                            playlist_text = resp.text
                            break
                        if resp.status_code in (401, 403) and attempt < 2:
                            fresh = server_ref.stream_cache.get_fresh_token_for_url(clean_base, force_refresh=True)
                            if fresh:
                                fetch_url = append_query(clean_base, fresh)
                                continue
                    except Exception as exc:
                        logger.debug(f"HLS variant fetch attempt {attempt + 1}/3 failed: {exc}")
                    time.sleep(0.3 * (attempt + 1))

                if playlist_text is None:
                    cached_text = server_ref.stream_cache.get_cached_variant(clean_base)
                    if cached_text:
                        playlist_text = cached_text
                        cache_tag = "HIT-DISK"
                    else:
                        self._send_bytes(last_status, b"HLS variant unavailable", "text/plain; charset=utf-8")
                        return

                token_query = fetch_url.split("?", 1)[1] if "?" in fetch_url else ""
                rewritten, seg_urls = self._rewrite_media_playlist(playlist_text, clean_base, token_query)
                server_ref.stream_cache.register_variant_playlist(fetch_url, playlist_text, seg_urls)
                self._send_bytes(
                    HTTPStatus.OK,
                    rewritten.encode("utf-8"),
                    "application/vnd.apple.mpegurl; charset=utf-8",
                    extra_headers={"X-Forja-Cache": cache_tag},
                )

            def _serve_hls_segment(self, target_url: str) -> None:
                if not target_url or not _is_allowed_proxy_url(target_url):
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid segment URL"})
                    return

                data, ctype, status, cache_tag = server_ref.stream_cache.get_or_fetch_segment(
                    target_url,
                    trigger_prefetch=True,
                )
                if status != 200 or data is None:
                    self._send_bytes(
                        status if 400 <= status < 600 else HTTPStatus.BAD_GATEWAY,
                        b"Segment unavailable",
                        "text/plain; charset=utf-8",
                        extra_headers={"X-Forja-Cache": cache_tag},
                    )
                    return

                total_len = len(data)
                range_header = self.headers.get("Range")
                start = 0
                end = total_len - 1
                resp_status = HTTPStatus.OK

                if range_header and range_header.startswith("bytes="):
                    try:
                        spec = range_header[6:].split(",", 1)[0].strip()
                        parts = spec.split("-", 1)
                        if parts[0]:
                            start = int(parts[0])
                            if parts[1]:
                                end = min(int(parts[1]), total_len - 1)
                        elif parts[1]:
                            start = max(0, total_len - int(parts[1]))
                        if 0 <= start <= end < total_len:
                            resp_status = HTTPStatus.PARTIAL_CONTENT
                        else:
                            start, end = 0, total_len - 1
                    except ValueError:
                        start, end = 0, total_len - 1

                chunk = data[start : end + 1] if resp_status == HTTPStatus.PARTIAL_CONTENT else data
                extra: Dict[str, str] = {
                    "Accept-Ranges": "bytes",
                    "X-Forja-Cache": cache_tag,
                }
                if resp_status == HTTPStatus.PARTIAL_CONTENT:
                    extra["Content-Range"] = f"bytes {start}-{end}/{total_len}"

                self._send_bytes(resp_status, chunk, ctype, cache_control="no-store", extra_headers=extra)

            def _serve_direct_download(
                self,
                video_id: str,
                stream_url: Optional[str],
                quality: str,
                title: str,
            ) -> None:
                """Stream a fragmented MP4 directly to the browser (Web Mode, zero disk usage)."""
                if not video_id:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Missing video_id"})
                    return
                ffmpeg_bin = find_ffmpeg()
                if not ffmpeg_bin:
                    self._send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": "FFmpeg unavailable on server"})
                    return

                stream_info = server_ref.api.resolve_stream(video_id, stream_url)
                variant = _select_variant(stream_info["variants"], quality)
                token_query = stream_info.get("token_query") or ""

                audio_track = None
                audio_group = variant.get("audio_group") or ""
                if audio_group and stream_info.get("audio_tracks"):
                    matching = [a for a in stream_info["audio_tracks"] if a.get("group_id") == audio_group] or stream_info["audio_tracks"]
                    defaults = [a for a in matching if a.get("default")]
                    audio_track = defaults[0] if defaults else matching[0]

                v_media = server_ref.api.fetch_media_playlist(variant["uri"], token_query)
                a_media = server_ref.api.fetch_media_playlist(audio_track["uri"], token_query) if audio_track else None

                tmp_dir = Path(tempfile.mkdtemp(prefix="forja_stream_"))
                proc = None
                try:
                    def write_remote_m3u8(path: Path, media: Dict[str, Any]) -> None:
                        segs = media["segments"]
                        max_d = max((int(s.get("duration") or 10) + 1 for s in segs), default=10)
                        lines = ["#EXTM3U", "#EXT-X-VERSION:3", f"#EXT-X-TARGETDURATION:{max_d}", "#EXT-X-MEDIA-SEQUENCE:0", "#EXT-X-PLAYLIST-TYPE:VOD"]
                        for s in segs:
                            if s.get("discontinuity"):
                                lines.append("#EXT-X-DISCONTINUITY")
                            lines.append(f"#EXTINF:{float(s.get('duration') or 8.0):.6f},")
                            lines.append(s["url"])
                        lines.append("#EXT-X-ENDLIST")
                        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

                    v_m3u8 = tmp_dir / "video.m3u8"
                    write_remote_m3u8(v_m3u8, v_media)

                    cmd = [
                        ffmpeg_bin, "-hide_banner", "-loglevel", "error",
                        "-protocol_whitelist", "file,http,https,tcp,tls,crypto",
                        "-allowed_extensions", "ALL",
                        "-f", "hls", "-i", str(v_m3u8),
                    ]
                    if a_media and a_media["segments"]:
                        a_m3u8 = tmp_dir / "audio.m3u8"
                        write_remote_m3u8(a_m3u8, a_media)
                        cmd.extend([
                            "-protocol_whitelist", "file,http,https,tcp,tls,crypto",
                            "-allowed_extensions", "ALL",
                            "-f", "hls", "-i", str(a_m3u8),
                            "-map", "0:v:0", "-map", "1:a:0",
                        ])
                    else:
                        cmd.extend(["-map", "0:v:0", "-map", "0:a:0?"])

                    cmd.extend([
                        "-c:v", "copy", "-c:a", "copy",
                        "-movflags", "frag_keyframe+empty_moov+default_base_moof",
                        "-f", "mp4", "pipe:1",
                    ])

                    safe_name = sanitize_filename(title, max_len=90) + ".mp4"
                    ascii_fallback = "".join(c if 32 <= ord(c) < 127 and c not in '"\\' else "_" for c in safe_name)
                    if not ascii_fallback.strip("_.mp4"):
                        ascii_fallback = f"forja_{video_id}.mp4"

                    self.send_response(HTTPStatus.OK)
                    self._add_cors_headers()
                    self.send_header("Content-Type", "video/mp4")
                    self.send_header(
                        "Content-Disposition",
                        f"attachment; filename=\"{ascii_fallback}\"; filename*=UTF-8''{quote(safe_name)}",
                    )
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.close_connection = True

                    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
                    proc = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.DEVNULL,
                        creationflags=creationflags,
                    )
                    assert proc.stdout is not None
                    while True:
                        chunk = proc.stdout.read(65536)
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass
                finally:
                    if proc is not None:
                        try:
                            proc.terminate()
                            proc.wait(timeout=3)
                        except Exception:
                            try:
                                proc.kill()
                            except Exception:
                                pass
                    shutil.rmtree(tmp_dir, ignore_errors=True)

            def do_HEAD(self) -> None:
                parsed = urlparse(self.path)
                path = parsed.path
                if path.startswith("/api/library/video/"):
                    item_id = unquote(path[len("/api/library/video/") :]).strip("/")
                    entry = server_ref.library.get_entry(item_id)
                    if entry:
                        self._serve_file_ranged(entry["path"], "video/mp4", head_only=True)
                        return
                self.send_response(HTTPStatus.NOT_FOUND)
                self.end_headers()

            def do_GET(self) -> None:
                parsed = urlparse(self.path)
                path = parsed.path
                qs = parse_qs(parsed.query)
                t0 = time.monotonic()

                def q1(name: str, default: str = "") -> str:
                    vals = qs.get(name)
                    return vals[0] if vals else default

                try:
                    if not path.startswith("/api/"):
                        self._serve_static("index.html" if path == "/" else path)
                        return

                    if path == "/api/events":
                        self._serve_sse()
                        return

                    if path == "/api/image_proxy":
                        self._serve_image_proxy(q1("url", ""))
                        return

                    if path == "/api/hls/segment":
                        self._serve_hls_segment(q1("url", ""))
                        return

                    if path == "/api/hls/variant":
                        self._serve_hls_variant(q1("url", ""))
                        return

                    if path == "/api/hls/master":
                        self._serve_hls_master(
                            video_id=q1("video_id", ""),
                            stream_url=q1("stream_url", "") or None,
                        )
                        return

                    if path == "/api/hls/offline_master":
                        vid = q1("video_id", "")
                        gaps = q1("gaps", "0") in ("1", "true", "yes")
                        playlist = server_ref.stream_cache.build_offline_master(vid, allow_online_gaps=gaps)
                        if not playlist:
                            self._send_json(HTTPStatus.NOT_FOUND, {"error": "No cached offline stream for this video"})
                            return
                        v_stat = server_ref.stream_cache.get_video_status(vid)
                        self._send_bytes(
                            HTTPStatus.OK,
                            playlist.encode("utf-8"),
                            "application/vnd.apple.mpegurl; charset=utf-8",
                            extra_headers={
                                "X-Forja-Cache": "CACHE-OFFLINE",
                                "X-Forja-Cached-Height": str(v_stat.get("preferred_height") or 0),
                                "X-Forja-Cached-Percent": str(v_stat.get("percent") or 0),
                            },
                        )
                        return

                    if path == "/api/hls/offline_variant":
                        vid = q1("video_id", "")
                        track = q1("track", "video")
                        gaps = q1("gaps", "0") in ("1", "true", "yes")
                        playlist = server_ref.stream_cache.build_offline_variant(vid, track=track, allow_online_gaps=gaps)
                        if not playlist:
                            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Offline variant unavailable"})
                            return
                        self._send_bytes(
                            HTTPStatus.OK,
                            playlist.encode("utf-8"),
                            "application/vnd.apple.mpegurl; charset=utf-8",
                            extra_headers={"X-Forja-Cache": "HIT-DISK"},
                        )
                        return

                    if path == "/api/health":
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "status": "ok",
                                "version": __version__,
                                "mode": "web" if server_ref.web_mode else "desktop",
                                "ffmpeg_available": bool(find_ffmpeg()),
                                "ffmpeg_path": find_ffmpeg() or "",
                                "platform": platform.system(),
                                "log_path": str(log_file_path()),
                            },
                        )
                        return

                    if path == "/api/direct-download":
                        self._serve_direct_download(
                            video_id=q1("video_id", ""),
                            stream_url=q1("stream_url", "") or None,
                            quality=q1("quality", "best"),
                            title=q1("title", "forja_video"),
                        )
                        return

                    if path == "/api/config":
                        self._send_json(HTTPStatus.OK, server_ref.config.get_all())
                        return

                    if path == "/api/stream_cache/stats":
                        self._send_json(HTTPStatus.OK, server_ref.stream_cache.get_stats())
                        return

                    if path == "/api/stream_cache/items":
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "items": server_ref.stream_cache.list_cached_videos(),
                                "stats": server_ref.stream_cache.get_stats(),
                            },
                        )
                        return

                    if path.startswith("/api/stream_cache/thumb/"):
                        vid = unquote(path[len("/api/stream_cache/thumb/") :]).strip("/")
                        thumb = server_ref.stream_cache.get_video_thumb_path(vid)
                        if thumb and thumb.is_file():
                            ctype, _ = mimetypes.guess_type(str(thumb))
                            self._send_bytes(
                                HTTPStatus.OK,
                                thumb.read_bytes(),
                                ctype or "image/jpeg",
                                "public, max-age=86400",
                            )
                            return
                        self._send_bytes(HTTPStatus.OK, FALLBACK_POSTER_SVG, "image/svg+xml", "no-store")
                        return

                    if path == "/api/stream_cache/videos":
                        raw_ids = q1("ids", "")
                        ids = [x.strip() for x in raw_ids.split(",") if x.strip()]
                        self._send_json(
                            HTTPStatus.OK,
                            {"videos": server_ref.stream_cache.get_videos_status_map(ids)},
                        )
                        return

                    if path == "/api/menu":
                        lang = q1("lang", server_ref.config.get("catalog_lang", "ar"))
                        self._send_json(HTTPStatus.OK, {"categories": server_ref.api.get_menu(lang=lang)})
                        return

                    if path == "/api/home":
                        lang = q1("lang", server_ref.config.get("catalog_lang", "ar"))
                        self._send_json(HTTPStatus.OK, server_ref.api.get_home(lang=lang))
                        return

                    if path.startswith("/api/category/"):
                        slug = unquote(path[len("/api/category/") :]).strip("/")
                        lang = q1("lang", server_ref.config.get("catalog_lang", "ar"))
                        self._send_json(HTTPStatus.OK, server_ref.api.get_category(slug=slug, lang=lang))
                        return

                    if path == "/api/search":
                        query_text = q1("q", "")
                        page = max(1, int(q1("page", "1") or "1"))
                        page_size = max(1, min(60, int(q1("page_size", "24") or "24")))
                        lang = q1("lang", server_ref.config.get("catalog_lang", "ar"))
                        self._send_json(
                            HTTPStatus.OK,
                            server_ref.api.search(
                                query=query_text,
                                page=page,
                                page_size=page_size,
                                lang=lang,
                            ),
                        )
                        return

                    if path.startswith("/api/content/"):
                        slug = unquote(path[len("/api/content/") :]).strip("/")
                        lang = q1("lang", server_ref.config.get("catalog_lang", "ar"))
                        detail = server_ref.api.get_content(slug=slug, lang=lang)
                        server_ref.stream_cache.backfill_from_content_detail(detail)
                        self._send_json(HTTPStatus.OK, detail)
                        return

                    if path.startswith("/api/stream/"):
                        video_id = unquote(path[len("/api/stream/") :]).strip("/")
                        stream_url = q1("stream_url", "") or None
                        info = server_ref.api.resolve_stream(video_id=video_id, stream_url=stream_url)
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "video_id": info["video_id"],
                                "variants": info["variants"],
                                "audio_tracks": info["audio_tracks"],
                                "subtitle_tracks": info["subtitle_tracks"],
                            },
                        )
                        return

                    if path == "/api/downloads":
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "tasks": server_ref.downloads.list_tasks(),
                                "summary": server_ref.downloads.get_summary(),
                            },
                        )
                        return

                    if path == "/api/library":
                        mp4_items = server_ref.library.scan(generate_thumbs=False)
                        for it in mp4_items:
                            it["source"] = "mp4"
                            it["offline_complete"] = True
                            it["percent"] = 100
                        cached_items = server_ref.stream_cache.list_cached_videos()
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "items": mp4_items,
                                "cached_items": cached_items,
                                "cache_stats": server_ref.stream_cache.get_stats(),
                                "total": len(mp4_items) + len(cached_items),
                                "download_dir": server_ref.config.get("download_dir", ""),
                            },
                        )
                        return

                    if path.startswith("/api/library/video/"):
                        item_id = unquote(path[len("/api/library/video/") :]).strip("/")
                        entry = server_ref.library.get_entry(item_id)
                        if not entry:
                            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Offline video not found"})
                            return
                        ctype, _ = mimetypes.guess_type(str(entry["path"]))
                        self._serve_file_ranged(entry["path"], ctype or "video/mp4")
                        return

                    if path.startswith("/api/library/thumb/"):
                        item_id = unquote(path[len("/api/library/thumb/") :]).strip("/")
                        thumb = server_ref.library.get_or_create_thumb(item_id)
                        if thumb and thumb.is_file():
                            self._send_bytes(HTTPStatus.OK, thumb.read_bytes(), "image/jpeg", "public, max-age=86400")
                            return
                        self._send_bytes(HTTPStatus.OK, FALLBACK_POSTER_SVG, "image/svg+xml", "no-store")
                        return

                    if path.startswith("/api/library/subtitle/"):
                        parts = [p for p in path[len("/api/library/subtitle/") :].split("/") if p]
                        if len(parts) == 2:
                            item_id, idx_str = parts
                            entry = server_ref.library.get_entry(item_id)
                            if entry:
                                subs = entry.get("subtitles") or []
                                idx = int(idx_str)
                                if 0 <= idx < len(subs):
                                    srt_path = Path(subs[idx]["path"])
                                    if srt_path.is_file():
                                        vtt = srt_to_vtt(srt_path.read_text(encoding="utf-8", errors="replace"))
                                        self._send_bytes(HTTPStatus.OK, vtt.encode("utf-8"), "text/vtt; charset=utf-8")
                                        return
                        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Subtitle not found"})
                        return

                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found"})
                except Exception as exc:
                    dur = (time.monotonic() - t0) * 1000
                    logger.error(f"GET {path} failed ({dur:.0f}ms): {exc}")
                    self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

            def do_POST(self) -> None:
                parsed = urlparse(self.path)
                path = parsed.path

                try:
                    data = self._read_json()

                    if path == "/api/log":
                        lvl = str(data.get("level", "info")).upper()
                        msg = str(data.get("message", ""))
                        extra = data.get("extra")
                        line = f"[UI] {msg}" + (f" | {json.dumps(extra, ensure_ascii=False)}" if extra else "")
                        if lvl == "ERROR":
                            logger.error(line)
                        elif lvl in ("WARN", "WARNING"):
                            logger.warning(line)
                        else:
                            logger.info(line)
                        self._send_json(HTTPStatus.OK, {"ok": True})
                        return

                    if path == "/api/log/open":
                        lp = log_file_path()
                        reveal = bool(data.get("reveal_folder", False))
                        ok = open_path_in_os(str(lp), reveal_folder=reveal)
                        self._send_json(HTTPStatus.OK, {"ok": ok, "path": str(lp)})
                        return

                    if path == "/api/config":
                        updated = server_ref.config.update(data)
                        server_ref.stream_cache.sync_root_if_changed()
                        logger.info(f"Config updated: {list(data.keys())}")
                        self._send_json(HTTPStatus.OK, updated)
                        return

                    if path == "/api/config/reset":
                        updated = server_ref.config.reset_advanced()
                        server_ref.stream_cache.sync_root_if_changed()
                        logger.info("Advanced settings reset to recommended defaults")
                        self._send_json(HTTPStatus.OK, updated)
                        return

                    if path == "/api/dialog/folder":
                        initial = str(server_ref.config.get("download_dir", ""))
                        chosen: Optional[str] = None
                        if server_ref.folder_picker:
                            chosen = server_ref.folder_picker(initial)
                        else:
                            chosen = _fallback_folder_dialog(initial)
                        if chosen:
                            updated = server_ref.config.update({"download_dir": chosen})
                            self._send_json(HTTPStatus.OK, {"path": updated["download_dir"], "config": updated})
                        else:
                            self._send_json(HTTPStatus.OK, {"path": None})
                        return

                    if path == "/api/dialog/cache_folder":
                        initial = str(server_ref.config.get("stream_cache_dir", ""))
                        chosen_cache: Optional[str] = None
                        if server_ref.folder_picker:
                            chosen_cache = server_ref.folder_picker(initial)
                        else:
                            chosen_cache = _fallback_folder_dialog(initial)
                        if chosen_cache:
                            updated = server_ref.config.update({"stream_cache_dir": chosen_cache})
                            server_ref.stream_cache.sync_root_if_changed()
                            self._send_json(
                                HTTPStatus.OK,
                                {
                                    "path": updated["stream_cache_dir"],
                                    "config": updated,
                                    "stats": server_ref.stream_cache.get_stats(),
                                },
                            )
                        else:
                            self._send_json(HTTPStatus.OK, {"path": None})
                        return

                    if path == "/api/stream_cache/meta":
                        vid = str(data.get("video_id") or "").strip()
                        if vid:
                            server_ref.stream_cache.update_video_metadata(vid, data, create=True)
                        self._send_json(HTTPStatus.OK, {"ok": bool(vid)})
                        return

                    if path == "/api/stream_cache/playback_state":
                        playing = bool(data.get("playing", False))
                        vid = str(data.get("video_id") or "").strip()
                        server_ref.stream_cache.set_playback_active(playing, video_id=vid)
                        self._send_json(HTTPStatus.OK, {"ok": True, "playing": playing})
                        return

                    if path.startswith("/api/stream_cache/complete/"):
                        vid = unquote(path[len("/api/stream_cache/complete/") :]).strip("/")
                        ok = server_ref.stream_cache.trigger_complete_video(vid, reason="manual")
                        self._send_json(
                            HTTPStatus.OK,
                            {"ok": ok, "video": server_ref.stream_cache.get_video_status(vid)},
                        )
                        return

                    if path.startswith("/api/stream_cache/export/"):
                        vid = unquote(path[len("/api/stream_cache/export/") :]).strip("/")
                        result = server_ref.stream_cache.export_video_to_mp4(vid)
                        self._send_json(HTTPStatus.OK, result)
                        return

                    if path == "/api/stream_cache/clear":
                        freed = server_ref.stream_cache.clear_all()
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "ok": True,
                                "freed_bytes": freed,
                                "stats": server_ref.stream_cache.get_stats(),
                            },
                        )
                        return

                    if path == "/api/downloads":
                        if isinstance(data.get("items"), list):
                            created = server_ref.downloads.enqueue_batch(data["items"])
                            self._send_json(HTTPStatus.CREATED, {"tasks": created})
                        else:
                            task = server_ref.downloads.enqueue(data)
                            self._send_json(HTTPStatus.CREATED, {"task": task.to_dict()})
                        return

                    if path == "/api/downloads/clear":
                        removed = server_ref.downloads.clear_finished()
                        self._send_json(HTTPStatus.OK, {"removed": removed})
                        return

                    if path.startswith("/api/downloads/"):
                        parts = [p for p in path[len("/api/downloads/") :].split("/") if p]
                        if len(parts) == 2:
                            tid, action = parts
                            ok = False
                            if action == "pause":
                                ok = server_ref.downloads.pause(tid)
                            elif action == "resume":
                                ok = server_ref.downloads.resume(tid)
                            elif action == "cancel":
                                ok = server_ref.downloads.cancel(tid)
                            elif action == "retry":
                                ok = server_ref.downloads.retry(tid)
                            self._send_json(HTTPStatus.OK, {"ok": ok})
                            return

                    if path == "/api/open":
                        target = str(data.get("path") or server_ref.config.get("download_dir", ""))
                        reveal = bool(data.get("reveal_folder", False))
                        ok = open_path_in_os(target, reveal_folder=reveal)
                        self._send_json(HTTPStatus.OK, {"ok": ok})
                        return

                    if path == "/api/cache/clear":
                        server_ref.api.cache.clear()
                        cleared_imgs = 0
                        if IMAGE_CACHE_DIR.exists():
                            for f in IMAGE_CACHE_DIR.iterdir():
                                if f.is_file():
                                    try:
                                        f.unlink()
                                        cleared_imgs += 1
                                    except Exception:
                                        pass
                        logger.info(f"Cache cleared (API memory cache + {cleared_imgs} cached images)")
                        self._send_json(HTTPStatus.OK, {"ok": True, "cleared_images": cleared_imgs})
                        return

                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found"})
                except Exception as exc:
                    logger.error(f"POST {path} failed: {exc}")
                    self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

            def do_DELETE(self) -> None:
                parsed = urlparse(self.path)
                path = parsed.path
                try:
                    if path.startswith("/api/downloads/"):
                        tid = path[len("/api/downloads/") :].strip("/")
                        ok = server_ref.downloads.remove(tid)
                        self._send_json(HTTPStatus.OK, {"ok": ok})
                        return
                    if path.startswith("/api/library/"):
                        item_id = unquote(path[len("/api/library/") :]).strip("/")
                        ok = server_ref.library.delete_item(item_id)
                        self._send_json(HTTPStatus.OK, {"ok": ok})
                        return
                    if path.startswith("/api/stream_cache/video/"):
                        vid = unquote(path[len("/api/stream_cache/video/") :]).strip("/")
                        freed = server_ref.stream_cache.delete_video(vid)
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "ok": freed > 0,
                                "freed_bytes": freed,
                                "stats": server_ref.stream_cache.get_stats(),
                            },
                        )
                        return
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found"})
                except Exception as exc:
                    logger.error(f"DELETE {path} failed: {exc}")
                    self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

        self.httpd = ThreadingHTTPServer((host, port), Handler)
        self.httpd.daemon_threads = True
        self.host, self.port = self.httpd.server_address[:2]
        self._thread: Optional[threading.Thread] = None
        logger.info(
            f"ForjaAppServer initialized v{__version__} on {self.url} "
            f"(mode={'web' if self.web_mode else 'desktop'}, ffmpeg={bool(find_ffmpeg())})"
        )

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.port}"

    def start_background(self) -> None:
        self._thread = threading.Thread(
            target=self.httpd.serve_forever,
            name="forja-http-server",
            daemon=True,
        )
        self._thread.start()

    def serve_forever(self) -> None:
        self.httpd.serve_forever()

    def stop(self) -> None:
        logger.info("ForjaAppServer shutting down...")
        self._shutdown_event.set()
        self.stream_cache.shutdown()
        self.downloads.shutdown()
        try:
            self.httpd.shutdown()
            self.httpd.server_close()
        except Exception:
            pass
