# Hosting Forja Publicly (GitHub Pages + Streaming Backend)

This guide explains how to host **Forja** as a public website so users can browse, search, and click **Download** directly from their browser (phone or PC) with zero installation.

---

## 1. Why You Need a Backend Server Alongside GitHub Pages

GitHub Pages only hosts static files (`web/index.html`, `styles.css`, `app.js`). During live testing against Forja.ma:
- `forja.ma` and `api.forja.ma` return **no CORS headers** (`Access-Control-Allow-Origin` is missing for third-party origins).
- `vod.forja.ma/snrt` and `vod.prod.forja.ma` return **`403 Forbidden`** when a browser sends a third-party `Origin` header (like `https://<user>.github.io`).

Therefore, the clean public architecture is:

```
User Browser (Phone / PC)
   │
   ├── 1. Loads UI instantly from GitHub Pages (FREE, unlimited static hosting)
   │      https://<your-username>.github.io/forja-desktop/
   │
   └── 2. Calls your Backend Server (HTTPS)
          ├── GET /api/home, /api/search, /api/content/...   (lightweight JSON proxy)
          └── GET /api/direct-download?video_id=...&quality=720
                │
                ▼
          Backend Server (FFmpeg HLS -> Fragmented MP4 pipe:1)
          • Pulls signed HLS segments from vod.prod.forja.ma with Forja headers
          • Streams lossless fragmented MP4 directly to the browser (ZERO server disk used!)
          • Browser immediately shows its native Save / Download bar (~1s startup!)
```

---

## 2. Cloud & Student Pack Options Compared (2025–2026)

Video downloading is **bandwidth-heavy** (outbound egress). A single 30-episode series at 720p is ~10–15 GB. Comparing your free/student options:

| Provider | Free Allowance / Student Benefit | Outbound Bandwidth (Egress) | Verdict for Forja |
|---|---|---|---|
| **Oracle Cloud Always Free (OCI)** | **2 ARM Ampere OCPUs + 12 GB RAM** free forever | **10 TB / month FREE** | **#1 Best Choice** (~15,000–20,000 episode downloads/mo at $0) |
| **AWS Free Plan** *(accounts created after Jul 15, 2025)* | **$100 + up to $100 bonus ($200 total)** for 6 months, with **hard spend cap** | 100 GB/mo free, then $0.09/GB deducted from credits (~2.2 TB total across $200) | Great for launching & testing safely (hard cap prevents surprise bills) |
| **AWS Lightsail** | Predictable VPS ($5/mo, often 3 months free promo) | **1 TB / month bundled** ($5 plan) or **2 TB** ($10 plan) | Much better egress deal than raw EC2 |
| **Microsoft Azure for Students** *(GitHub Student Pack)* | **$100 free credit** (active in GitHub Student Pack, no card required for eligible students) | 100 GB/mo free, then ~$0.087/GB from credits (~1.1 TB total) | Solid backup option using your GitHub Student Pack |
| **GitHub Student Pack — DigitalOcean / AWS** | DigitalOcean **ended** its GitHub Student Pack credit; AWS moved to AWS Educate/Academy & LocalStack | — | Use **Azure for Students** or **AWS Free Plan** instead |
| **Heroku** *(GitHub Student Pack)* | ~$13/mo student credits (24 months) | 30s HTTP request timeout | **Not suitable** for streaming large video downloads (cuts off after 30s) |

> **Important Geo-Check Before Choosing a Region:** Test running `curl -s "https://api.forja.ma/pages/proxy/content/2356/stream_url"` from your chosen VPS region (e.g., **EU West — Paris / Madrid / Frankfurt** is closest to Morocco with lowest latency and best CDN peering!).

---

## 3. Quick Deployment Steps

### Step A — Deploy the Backend (Docker + Caddy Automatic HTTPS)
On your Ubuntu/ARM VPS (Oracle Cloud / AWS EC2 / Azure VM):

```bash
git clone https://github.com/<your-username>/forja-desktop.git
cd forja-desktop
docker build -t forja-web .
docker run -d --restart unless-stopped --name forja-web \
  -p 127.0.0.1:8080:8080 \
  -e FORJA_WEB_MODE=1 \
  -e FORJA_CORS_ORIGIN="https://<your-username>.github.io" \
  forja-web
```

Put **Caddy** (or Cloudflare Tunnel if you don't own a domain) in front for free automatic HTTPS:
```caddyfile
api.yourdomain.com {
    reverse_proxy 127.0.0.1:8080 {
        flush_interval -1
    }
}
```
*(Setting `flush_interval -1` ensures Caddy streams video chunks immediately to the browser without buffering!)*

### Step B — Deploy the UI on GitHub Pages
1. Copy `web/` to your `gh-pages` branch (or configure GitHub Pages to publish from `/web`).
2. Edit `web/config.js` on your GitHub Pages branch:
   ```js
   window.FORJA_API_BASE = "https://api.yourdomain.com";
   ```
3. Push! The UI automatically detects `mode: "web"` from `/api/health`, switches the sidebar badge to `FORJA WEB`, hides desktop-only local folder settings, and triggers native browser downloads via `/api/direct-download`.

---

## 4. Production Safety Tips (If It Goes Viral!)
- **Rate-limit concurrent FFmpeg downloads** (e.g., max 4–6 concurrent `/api/direct-download` streams via Nginx/Caddy `limit_conn` or a Python semaphore) so one spike doesn't saturate CPU/bandwidth.
- **Keep the Desktop `.exe` prominently linked** in your GitHub Pages header/README! Desktop users download **directly from Forja's CDN** using **0 bytes of your server bandwidth** — reserving your free cloud server for phone/quick-web users.
- **Set a billing alarm / budget alert** if using AWS/Azure, and stay on the AWS Free Plan (which enforces a hard spend cap).
