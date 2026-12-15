<div align="center">
  <img src="./assets/icon.png" alt="Forja VIP" width="128" height="128" />
  <h1>Forja VIP — فرجة VIP</h1>
  <p><strong>A fast, modern desktop cinema suite to browse, stream in-app, and batch-download free Moroccan movies, series, theatre plays, and documentaries from Forja.ma in up to 1080p Full HD.</strong></p>

  <p>
    <a href="./README.md">الدارجة المغربية</a> ·
    <a href="./README.ar.md">العربية</a> ·
    <a href="./README.fr.md">Français</a> ·
    <strong>English</strong>
  </p>

  <p>
    <a href="https://github.com/abderrahmane-abt/ForjaVIP/releases/latest/download/ForjaVIP-Windows-x64.exe">
      <img src="https://img.shields.io/badge/Direct_Download_Windows-ForjaVIP_Windows_x64.exe-b814f5?style=for-the-badge&logo=windows&logoColor=white" alt="Download for Windows" />
    </a>
    <a href="https://github.com/abderrahmane-abt/ForjaVIP/releases">
      <img src="https://img.shields.io/badge/All_Releases-GitHub_Releases-7c14e8?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Releases" />
    </a>
  </p>
</div>

---

## What is Forja VIP?

**Forja VIP** is a standalone desktop application (Windows & Linux) that lets you browse, **stream directly inside the app**, manage a built-in **Offline Media Library**, and **batch-download** free public Moroccan VOD content from **[Forja.ma](https://forja.ma)** (SNRT's official public streaming platform).

The Windows `.exe` release is **100% standalone with FFmpeg bundled inside** — beginners don't need to install Python, FFmpeg, or any extra dependencies.

---

## Quick Start for Beginners (3 Simple Steps)

1. **Download:** Click the purple **Direct Download Windows** button above (or visit **[Releases](https://github.com/abderrahmane-abt/ForjaVIP/releases)** and download `ForjaVIP-Windows-x64.exe`).
2. **Launch:** Double-click `ForjaVIP-Windows-x64.exe`.
   > **Windows SmartScreen Note:** On first launch, Windows may show a SmartScreen warning because this is a free open-source app without a paid commercial certificate. Simply click **"More info"** and then **"Run anyway"**.
3. **Watch or Download:**
   - Search any title (supports Moroccan Darija spellings like `lalla mnana` or `kabor`, or paste any `forja.ma/content/...` URL).
   - Click **Watch** to stream immediately in the built-in Cinema Player, or **Download** to save movies or full seasons as clean `.mp4` files.
   - The side menu starts **closed by default** for an immersive full-width view — click the **☰** button in the top bar anytime to open it.

---

## Key Features

- **Built-in Cinema Video Player (HLS.js + Local MP4):**
  - Stream episodes, movies, and **official trailers** right inside the app.
  - Interactive quality switcher (`Auto`, `1080p`, `720p`, `360p`, `180p`), subtitle track toggle, and Next Episode button.
  - Keyboard shortcuts: `Space` (Play/Pause), `Left`/`Right` (±10s), `Up`/`Down` (Volume), `M` (Mute), `F` (Fullscreen), `Esc` (Close).
- **Offline Media Library:**
  - Automatically scans your download folder (`Show/Saison 01/...`), extracts local thumbnails, streams `.mp4` with instant byte-range seeking, and loads sidecar `.srt` subtitles offline.
- **Zero-Drift Multi-Threaded Native HLS Downloader:**
  - Parallel segment downloader (2–16 workers) with **no `yt-dlp` required**.
  - Lossless MP4 remuxing via FFmpeg (`-f hls -c copy -movflags +faststart`) with **0.00 ms A/V drift**.
  - Batch whole-season queueing, Pause/Resume (skips finished chunks), crash recovery, automatic folder organization, and VTT → `.srt` subtitle downloading/embedding (`AR`, `FR`, `EN`, `TZM`).
- **Smart Local Watch Cache & Slow Wi-Fi Mode (New in v2.1):**
  - **Save Watched Parts Locally:** Toggleable in Settings — saves watched HLS segments on disk using token-free keys so rewatching an episode days or weeks later plays saved parts instantaneously from disk (even completely offline) and seamlessly pulls only unwatched parts from the internet.
  - Full control over **Cache Folder** (native Browse picker), **Max Storage Cap** (e.g. `10 GB`, automatically stops saving once reached, plus optional LRU auto-eviction in Advanced Settings), live usage bar, and 1-click **Clear Watch Cache**.
  - **Slow Wi-Fi Mode (Anti-Buffering):** 1-click toggle inside Settings and directly in the Cinema Player — fast-start quality, deep 3–5 min buffer cushion, 3-worker parallel look-ahead segment prefetching, automatic BunnyCDN `403` token renewal mid-playback, and automatic fatal error recovery.
- **Neon Violet VIP Theme, Trilingual & RTL:**
  - Supports **Arabic** (default with full RTL), **French**, and **English**.
  - Cast & Crew portrait gallery, local disk cover cache for slow Wi-Fi connections, and smart Darija transliteration search.
- **Beginner-Safe Settings:**
  - Displays only the 3 essential controls by default (Download Folder, Quality, Catalog Language), with a locked-off **Advanced Settings** toggle at the top (showing a caution banner + 1-click Reset to Recommended defaults when unlocked).

---

## Running from Source (Developers)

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

- **Public Web Hosting Mode:** Ready for GitHub Pages + Docker VPS (`FORJA_WEB_MODE=1`, see [`HOSTING.md`](./HOSTING.md)).
- **Emergency Fallback:** Includes [`fallback/`](./fallback) (Chrome MV3 token-sniffer extension + local bridge) compatible with `cli.py --url`.

---

## Disclaimer & License

**Forja.ma** is a free public Moroccan streaming platform operated by SNRT. This tool is intended solely for personal offline viewing of publicly accessible free content.

MIT License — see [`LICENSE`](./LICENSE).

<p align="center">
  Made with ♥ by <strong>Moorix101</strong>
</p>
