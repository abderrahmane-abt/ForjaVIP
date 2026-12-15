# Forja Desktop v2.0 — Technical Architecture & API Reference

Unified architecture reference covering the merged **Forja Desktop** + **ForjaStream** flagship release.

---

## 1. Repository Layout

```text
ForjaDesktop/
├── app.py                        # Desktop entry point (pywebview / --browser / --server-only)
├── cli.py                        # Headless CLI batch downloader (native zero-drift HLS engine)
├── build.py                      # Cross-platform PyInstaller single-file builder w/ bundled FFmpeg
├── Dockerfile                    # Docker image for FORJA_WEB_MODE=1 VPS hosting
├── docs/
│   ├── API_AND_DESIGN.md         # Technical architecture & API reference
│   └── HOSTING.md                # GitHub Pages + Oracle/AWS/Azure VPS deployment guide
├── README.md                     # English user & developer documentation
├── README.ar.md                  # Arabic user & developer documentation
├── LICENSE                       # MIT License
├── requirements.txt              # Runtime dependencies (requests, pywebview, rich)
├── requirements-build.txt        # + pyinstaller, imageio-ffmpeg
├── .github/workflows/release.yml # Automated Windows + Linux release pipeline
├── assets/                       # icon.ico, icon.png
├── forja/
│   ├── __init__.py               # __version__ = "2.0.0", __app_name__ = "Forja Desktop"
│   ├── config.py                 # ConfigManager (~/.forja-desktop/config.json), cache/log paths, find_ffmpeg()
│   ├── logger.py                 # Rotating diagnostic logger (forja.log next to exe/app, 5MB x 3)
│   ├── api.py                    # ForjaAPI: TTLCache, Darija fuzzy search, cast photos, trailers, double-slash fix, HLS parser
│   ├── downloader.py             # DownloadManager: 8-16 workers, pause/resume, VTT->SRT, 0-drift -f hls remuxer
│   ├── library.py                # OfflineLibrary: recursive MP4 scanner, cached FFmpeg thumbnails, SRT->VTT converter
│   └── server.py                 # ForjaAppServer: HTTP/1.1 + SSE + HLS Proxy + Disk Image Proxy + Ranged MP4 Library + Web Mode
├── web/
│   ├── index.html                # Dark Obsidian + Crimson/Gold Cinema shell + In-App Video Player overlay
│   ├── styles.css                # Complete UI + RTL + .fselect + Cast Gallery + Offline Library + Cinema Player
│   ├── config.js                 # window.FORJA_API_BASE override for GitHub Pages static hosting
│   ├── hls.min.js                # Local bundled HLS.js (works offline, zero CDN dependency)
│   ├── icon.svg                  # Brand vector mark
│   └── app.js                    # Pure vanilla JS SPA (FR/AR/EN + RTL, SSE, Cinema Player, Offline Library)
├── fallback/                     # Emergency Chrome MV3 token-sniffer extension + forjaserver.py
└── dist/                         # Compiled standalone executable (ForjaDesktop.exe)
```

---

## 2. HTTP & SSE Endpoints (`forja/server.py`)

### Catalog & Metadata (`GET`)
- `GET /api/health` -> `{ status, version, mode, ffmpeg_available, ffmpeg_path, platform, log_path }`
- `GET /api/menu?lang={fr|ar}` -> `{ categories: [...] }`
- `GET /api/home?lang={fr|ar}` -> `{ featured: [...], shelves: [...] }` (includes *Tendances Forja* `top-forja`, *Top Populaire*, and category rows; featured items include `trailer_url` & `trailer_video_id`)
- `GET /api/category/{slug}?lang={fr|ar}` -> `{ id, slug, name, total, genres, items }`
- `GET /api/search?q=...&page=1&page_size=24&lang={fr|ar}` -> `{ query, corrected_query, direct_slug, total, page, last_page, items }` (supports direct `forja.ma/content/...` paste + Darija transliteration fallback)
- `GET /api/content/{slug}?lang={fr|ar}` -> full show/movie details, `trailer_url`, `cast: [{ id, name, slug, photo }]`, `directors`, `genres`, `movie` or sorted `seasons[].episodes[]`, `similars`
- `GET /api/stream/{video_id}?stream_url=...` -> `{ video_id, variants, audio_tracks, subtitle_tracks }`

### In-App Cinema HLS Streaming Proxy (`GET`)
- `GET /api/hls/master?video_id=...&stream_url=...` -> resolves & signs stream (episodes, movies, or trailers), rewrites variants + `#EXT-X-MEDIA` audio & subtitle playlists to `/api/hls/variant?url=...`
- `GET /api/hls/variant?url=...` -> rewrites media playlist segments & `#EXT-X-MAP` to `/api/hls/segment?url=...` preserving BunnyCDN tokens
- `GET /api/hls/segment?url=...` -> streams `.ts`/`.m4s`/`.vtt` segments with Forja `Origin`/`Referer` headers and Range pass-through

### Local Disk Image Cache Proxy (`GET`)
- `GET /api/image_proxy?url=...` -> caches covers in `~/.forja-desktop/cache/images/` (SHA1 key) with retry session and inline Moroccan-crimson SVG fallback on error

### Offline Media Library (`GET` / `HEAD` / `DELETE`)
- `GET /api/library` -> `{ items: [...], total, download_dir }` (recursively scans `download_dir`, enriches with download history & sidecar `.srt` tracks)
- `GET` / `HEAD /api/library/video/{item_id}` -> streams local `.mp4` with full HTTP `206 Partial Content` byte-range seeking
- `GET /api/library/thumb/{item_id}` -> serves cached FFmpeg frame snapshot (`~/.forja-desktop/cache/thumbs/`)
- `GET /api/library/subtitle/{item_id}/{idx}` -> converts sidecar `.srt` to `text/vtt; charset=utf-8` on the fly
- `DELETE /api/library/{item_id}` -> safely deletes local video, sidecar `.srt`, cached thumb, and empty parent season folders

### Downloads, SSE, Config & Diagnostics
- `GET /api/events` -> Server-Sent Events (`init`, `task_update`, `task_removed`, `tasks_reset`, `summary`, `: ping`)
- `GET /api/direct-download?video_id=...&stream_url=...&quality=best&title=...` -> Web Mode zero-disk fragmented MP4 stream
- `GET /api/downloads`, `POST /api/downloads`, `POST /api/downloads/clear`, `POST /api/downloads/{id}/{pause|resume|cancel|retry}`, `DELETE /api/downloads/{id}`
- `GET /api/config`, `POST /api/config`, `POST /api/dialog/folder`, `POST /api/open`, `POST /api/cache/clear`
- `POST /api/log` -> appends frontend diagnostics into `forja.log`
- `POST /api/log/open` -> opens `forja.log` in native viewer
