<div align="center">
  <img src="./assets/icon.png" alt="Forja VIP Logo" width="112" />
  <h1>Forja VIP</h1>
  <p><strong>Desktop Cinema Suite to Browse, Stream, and Batch-Download Free Moroccan VOD Content from Forja.ma in up to 1080p Full HD</strong></p>

  <p>
    <strong>English</strong> ·
    <a href="./README.ar.md">العربية</a> ·
    <a href="./README.ma.md">الدارجة المغربية</a>
  </p>

  <p>
    <a href="https://github.com/abderrahmane-abt/ForjaVIP/releases/latest/download/ForjaVIP-Windows-x64.exe">
      <img src="https://img.shields.io/badge/Direct_Download_Windows-ForjaVIP_Windows_x64.exe-b814f5?style=for-the-badge&logo=windows&logoColor=white" alt="Download for Windows" />
    </a>
    <a href="https://github.com/abderrahmane-abt/ForjaVIP/releases">
      <img src="https://img.shields.io/badge/All_Releases-GitHub_Releases-7c14e8?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Releases" />
    </a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/HLS.js-000000?style=for-the-badge&logo=javascript&logoColor=white" alt="HLS.js" />
    <img src="https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white" alt="FFmpeg" />
    <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
  </p>
</div>

---

## Overview

**Forja VIP** is a standalone desktop application (Windows & Linux) for browsing, **streaming directly inside the app**, managing an **Offline Media Library**, and **batch-downloading** free public Moroccan movies, series, theatre plays, and documentaries from **[Forja.ma](https://forja.ma)** (SNRT's official public streaming platform).

The Windows `.exe` release is **100% standalone with FFmpeg bundled inside** — no Python, FFmpeg, or external tools required.

---

## Quick Start (Windows Release)

1. **Download:** Click **Direct Download Windows** above or download `ForjaVIP-Windows-x64.exe` from **[Releases](https://github.com/abderrahmane-abt/ForjaVIP/releases)**.
2. **Launch:** Double-click `ForjaVIP-Windows-x64.exe`.
   > **Windows SmartScreen Note:** On first launch, Windows may show a SmartScreen warning because this is a free open-source binary without a commercial code-signing certificate. Click **More info** and then **Run anyway**.
3. **Watch or Download:**
   - Search any title (supports Moroccan Darija spellings such as `lalla mnana` or `kabor`, or paste any `forja.ma/content/...` URL).
   - Click **Watch** to stream immediately in the built-in Cinema Player, or **Download** to save movies and full seasons as clean `.mp4` files.

---

## Key Features

- **Built-in Cinema Video Player (HLS.js + Local MP4):**
  - Streams episodes, movies, and official trailers directly in-app.
  - Interactive quality switcher (`Auto`, `1080p`, `720p`, `360p`, `180p`), subtitle toggles, and Next Episode controls.
  - Keyboard shortcuts: `Space` (Play/Pause), `Left`/`Right` (±10s), `Up`/`Down` (Volume), `M` (Mute), `F` (Fullscreen), `Esc` (Close).
- **Offline Media Library:**
  - Automatically scans your downloads folder (`Show/Saison 01/...`), extracts cached thumbnails, serves local `.mp4` files with byte-range seeking, and loads sidecar `.srt` subtitles offline.
- **Zero-Drift Multi-Threaded Native HLS Downloader:**
  - Parallel segment engine (2–16 workers) with no `yt-dlp` dependency.
  - Lossless MP4 remuxing via FFmpeg (`-f hls -c copy -movflags +faststart`) with **0.00 ms A/V drift**.
  - Whole-season batch queueing, Pause/Resume, crash recovery, automatic folder organization, and VTT-to-SRT subtitle extraction (`AR`, `FR`, `EN`, `TZM`).
- **Smart Local Watch Cache, >=85% Idle Auto-Complete & True Offline Mode (v2.2.1):**
  - **Save Watched Parts Locally:** Optional Settings toggle that persists watched HLS segments (video + audio) using token-free keys — rewatching days or weeks later plays saved parts instantaneously from disk and pulls only unwatched parts from the internet.
  - **Smart `>=85%` Intro/Outro Idle Auto-Complete:** Once you watch 85%+ of an episode (skipping intro/credits), pauses with **0 bytes/s** while you're watching and automatically fetches only the tiny missing parts once you stop watching so it becomes **100% Offline Ready**.
  - **True Offline Mode UI + Unified Offline Library & Downloads:** 1-click **Offline Mode** topbar switch (plus automatic Offline Mode fallback if Wi-Fi drops), displaying downloaded `.mp4` files AND auto-saved Watch Cache episodes with 1-click **Save as MP4 (0 MB network)**, **Finish Remaining %**, and single-episode delete.
  - **Custom Folder & Storage Cap:** Configurable Watch Cache folder (native Browse picker), storage limit (e.g. `10 GB`, automatically stops saving once reached, or LRU auto-evict in Advanced Settings), and live usage bar.
  - **Slow Wi-Fi Mode (Anti-Buffering):** 1-click toggle in Settings and inside the Cinema Player — fast-start quality, deep 3–5 min buffer cushion, parallel look-ahead prefetching, automatic BunnyCDN `403` token renewal, and automatic fatal error recovery.
- **Trilingual Interface & Local Cover Cache:**
  - Supports Arabic (RTL), French, and English, with smart Darija transliteration search and local disk cover caching for slow connections.
- **Beginner-Safe Settings:**
  - Exposes the 3 essential controls by default (Download Folder, Quality, Catalog Language), with a locked-off Advanced Settings section and 1-click Reset.

---

## Project Structure

```text
ForjaVIP/
├── app.py                        # Desktop entry point (pywebview / --browser / --server-only)
├── cli.py                        # Headless CLI batch downloader
├── build.py                      # Single-file PyInstaller builder with bundled FFmpeg
├── Dockerfile                    # Docker image for FORJA_WEB_MODE=1 hosting
├── assets/                       # Application icons (icon.png, icon.ico)
├── docs/
│   ├── API_AND_DESIGN.md         # Internal architecture and API reference
│   └── HOSTING.md                # GitHub Pages + Docker VPS deployment guide
├── forja/
│   ├── api.py                    # Catalog API, TTL cache, Darija fuzzy search, HLS signing
│   ├── downloader.py             # Multi-threaded zero-drift HLS downloader
│   ├── library.py                # Offline media library scanner and thumbnail cache
│   ├── server.py                 # Local HTTP/SSE server, HLS proxy, and Web Mode
│   ├── stream_cache.py           # Smart Watch Cache, GB cap, and Slow Wi-Fi prefetcher
│   ├── config.py                 # Persistent configuration and FFmpeg resolution
│   └── logger.py                 # Rotating diagnostic logger
├── web/                          # Frontend Cinema UI (HTML, CSS, JS, bundled HLS.js)
├── fallback/                     # Emergency Chrome MV3 extension + local bridge
├── requirements.txt              # Runtime dependencies
├── requirements-build.txt        # Packaging dependencies
└── LICENSE                       # MIT License
```

---

## Running from Source

```bash
git clone https://github.com/abderrahmane-abt/ForjaVIP.git
cd ForjaVIP
pip install -r requirements.txt

# Launch Desktop App
python app.py

# Headless CLI Batch Downloader
python cli.py --search "lalla mnana"
python cli.py --slug dar-al-warata --episodes 1-3 --quality 720

# Build standalone executable with bundled FFmpeg
pip install -r requirements-build.txt
python build.py
```

- **Architecture & API Docs:** See [`docs/API_AND_DESIGN.md`](./docs/API_AND_DESIGN.md).
- **Web Hosting Mode:** Ready for GitHub Pages + Docker VPS (`FORJA_WEB_MODE=1`) — see [`docs/HOSTING.md`](./docs/HOSTING.md).
- **Emergency Fallback:** Includes [`fallback/`](./fallback) (Chrome MV3 token capture extension + local bridge) compatible with `cli.py --url`.

---

## Disclaimer & License

**Forja.ma** is a free public Moroccan streaming platform operated by SNRT. This tool is intended solely for personal offline viewing of publicly accessible free content.

Licensed under the **MIT License** — see [`LICENSE`](./LICENSE).
