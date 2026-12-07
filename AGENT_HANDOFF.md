# Antigravity Agent Handoff — Forja VIP (Forja Desktop v2.0)

> Unified engineering handoff for **Forja VIP** — combining the native zero-drift HLS downloader, in-app Cinema Player, Offline Media Library, smart Darija search, CLI, and Web Hosting Mode into one clean repository.
>
> Companion references: [`API_AND_DESIGN.md`](./API_AND_DESIGN.md), [`README.md`](./README.md), [`HOSTING.md`](./HOSTING.md).

---

## 1. Critical Engineering Invariants (DO NOT REGRESS!)

1. **Double-Slash Normalization Before BunnyCDN Signing (`forja/api.py`):**
   - Both episode proxy responses and `trailer_stream_url` frequently contain `//vod/SNRT/...`. Always run `normalize_url_path()` BEFORE calling `https://vod.forja.ma/snrt?url=...` so BunnyCDN `token_path` never 403s.
2. **Zero-Drift `-f hls` FFmpeg Remuxing (`forja/downloader.py` & `forja/server.py`):**
   - Never use `-f concat` on Forja's separate AAC `.ts` segments (causes ~28s A/V drift). Always write local `video.m3u8` / `audio.m3u8` preserving `#EXT-X-DISCONTINUITY` and feed FFmpeg via `-f hls`.
3. **No Keyboard Emojis in UI (`web/`):**
   - Keep the UI crisp with minimal inline SVG icons only. Keep the sidebar & settings `"Made with ♥ by Moorix101"` badge pinned `dir="ltr"` for RTL compatibility.
4. **Custom Dark Controls (`web/app.js`, `web/styles.css`):**
   - Always use `fselectHtml()` / `bindFSelect()` and `.ep-checkbox` / `.toggle` instead of raw `<select>` to keep dark themes consistent across Edge WebView2 and Linux WebKitGTK.
5. **No-Referrer + Local Image Cache:**
   - Keep `<meta name="referrer" content="no-referrer" />` and `referrerpolicy="no-referrer"` on external `<img>` tags, and route covers through `/api/image_proxy` in Desktop Mode (while keeping direct URLs in `FORJA_WEB_MODE=1` to save VPS bandwidth).
6. **FFmpeg Bundling Guard (`build.py`):**
   - On Windows with Chocolatey, `shutil.which("ffmpeg")` may return a tiny 392 KB shim (`C:\ProgramData\chocolatey\bin\ffmpeg.EXE`). `build.py` requires size `> 5 MB` and checks `imageio-ffmpeg` first, then the real Chocolatey binary.
7. **Section 6 Fallback Preserved (`fallback/`):**
   - Keep `fallback/` (Chrome MV3 extension + `forjaserver.py`) in the repository; `cli.py --url "<captured_m3u8>"` ingests extension-captured signed URLs directly.
