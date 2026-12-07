#!/usr/bin/env python3
"""
Forja Desktop CLI (v2.0) — Headless Single-App Batch Downloader
Powered by Forja's native zero-drift multi-threaded HLS engine (no yt-dlp required).
Also supports pre-signed fallback M3U8 URLs captured via fallback/extension.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from forja import __app_name__, __version__
from forja.api import ForjaAPI
from forja.config import ConfigManager, find_ffmpeg
from forja.downloader import DownloadManager
from forja.logger import configure_utf8_stdio, setup_logging

configure_utf8_stdio()

try:
    from rich.console import Console
    from rich.progress import BarColumn, Progress, TaskProgressColumn, TextColumn, TimeRemainingColumn
    from rich.table import Table

    HAS_RICH = True
    console = Console()
except ImportError:
    HAS_RICH = False
    console = None


def parse_episode_selection(spec: str, total: int) -> List[int]:
    """Parse '1,3,5-8' into sorted 1-based indices within [1, total]."""
    indices = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo_s, hi_s = part.split("-", 1)
            lo = max(1, int(lo_s.strip()))
            hi = min(total, int(hi_s.strip()))
            for n in range(lo, hi + 1):
                indices.add(n)
        else:
            n = int(part)
            if 1 <= n <= total:
                indices.add(n)
    return sorted(indices)


def run_download_batch(
    dm: DownloadManager,
    items: List[Dict[str, Any]],
) -> int:
    """Enqueue items on DownloadManager and wait until all finish with live progress."""
    if not find_ffmpeg():
        print("[ERROR] FFmpeg not found on PATH or bundled. Please install FFmpeg to remux MP4s.", file=sys.stderr)
        return 1

    created = dm.enqueue_batch(items)
    target_ids = [t["id"] for t in created]
    id_set = set(target_ids)

    if HAS_RICH and console is not None:
        with Progress(
            TextColumn("[bold cyan]{task.description}"),
            BarColumn(bar_width=36),
            TaskProgressColumn(),
            TextColumn("{task.fields[info]}"),
            TimeRemainingColumn(),
            console=console,
        ) as progress:
            bars = {
                t["id"]: progress.add_task(t["title"][:34], total=100.0, info="Queued")
                for t in created
            }
            while True:
                tasks = [t for t in dm.list_tasks() if t["id"] in id_set]
                all_done = True
                for t in tasks:
                    spd = f"{t['speed_bps'] / (1024 * 1024):.1f} MB/s" if t["speed_bps"] > 0 else t["phase_detail"]
                    progress.update(bars[t["id"]], completed=float(t["progress"] or 0), info=spd)
                    if t["status"] not in ("completed", "failed", "cancelled"):
                        all_done = False
                if all_done:
                    break
                time.sleep(0.25)
    else:
        while True:
            tasks = [t for t in dm.list_tasks() if t["id"] in id_set]
            done_cnt = sum(1 for t in tasks if t["status"] in ("completed", "failed", "cancelled"))
            active = [t for t in tasks if t["status"] == "downloading"]
            if active:
                cur = active[0]
                print(
                    f"\r[{done_cnt}/{len(tasks)}] {cur['title'][:36]} — {cur['progress']:.1f}% "
                    f"({cur['speed_bps'] / (1024 * 1024):.1f} MB/s)   ",
                    end="",
                    flush=True,
                )
            if done_cnt == len(tasks):
                print()
                break
            time.sleep(0.4)

    final_tasks = [t for t in dm.list_tasks() if t["id"] in id_set]
    failed = 0
    for t in final_tasks:
        if t["status"] == "completed":
            mb = (t.get("file_size_bytes") or 0) / (1024 * 1024)
            print(f"[OK] {t['output_path']} ({mb:.1f} MB)")
        else:
            failed += 1
            print(f"[FAIL] {t['title']}: {t.get('error') or t['status']}", file=sys.stderr)
    return 1 if failed else 0


def print_search_results(items: List[Dict[str, Any]]) -> None:
    if HAS_RICH and console is not None:
        table = Table(title="Forja Search Results")
        table.add_column("#", style="cyan", width=4)
        table.add_column("Title", style="bold")
        table.add_column("Type", width=8)
        table.add_column("Year", width=6)
        table.add_column("Slug", style="dim")
        for idx, it in enumerate(items, 1):
            table.add_row(
                str(idx),
                it.get("name", ""),
                "Series" if it.get("is_series") else "Film",
                it.get("year", ""),
                it.get("slug", ""),
            )
        console.print(table)
    else:
        for idx, it in enumerate(items, 1):
            print(f"{idx:2d}. {it.get('name')} ({it.get('year') or '-'}) — slug: {it.get('slug')}")


def interactive_mode(api: ForjaAPI, dm: DownloadManager, quality: str, sub_lang: str, lang: str) -> int:
    print(f"{__app_name__} CLI v{__version__} (Headless Native HLS Engine)")
    q = input("Search Forja (title or forja.ma URL): ").strip()
    if not q:
        return 0
    res = api.search(q, page=1, page_size=20, lang=lang)
    items = res.get("items") or []
    if not items:
        print("No matching titles found.")
        return 0
    if res.get("corrected_query"):
        print(f"Smart match used: '{res['corrected_query']}'")
    print_search_results(items)
    choice = input(f"Choose 1-{len(items)} (0 to cancel): ").strip()
    if not choice.isdigit() or int(choice) < 1 or int(choice) > len(items):
        return 0
    selected = items[int(choice) - 1]
    detail = api.get_content(selected["slug"], lang=lang)

    if not detail.get("is_series") and detail.get("movie"):
        m = detail["movie"]
        return run_download_batch(
            dm,
            [
                {
                    "video_id": m["id"],
                    "title": detail["name"],
                    "year": detail.get("year", ""),
                    "slug": detail["slug"],
                    "stream_url": m.get("stream_url", ""),
                    "quality": quality,
                    "subtitle_lang": sub_lang,
                }
            ],
        )

    all_eps = []
    for s in detail.get("seasons", []):
        for ep in s.get("episodes", []):
            all_eps.append(ep)
    if not all_eps:
        print("No episodes found.")
        return 1

    print(f"\n{detail['name']} — {len(all_eps)} episode(s):")
    for idx, ep in enumerate(all_eps, 1):
        print(f"  {idx:3d}. S{ep['season_number']:02d}E{ep['episode_number']:02d} — {ep['name']}")

    ep_sel = input("\nSelect episodes (e.g. '1', '1-5', '1,3,7', or 'all'): ").strip().lower()
    if not ep_sel:
        return 0
    if ep_sel == "all":
        chosen_eps = all_eps
    else:
        idxs = parse_episode_selection(ep_sel, len(all_eps))
        chosen_eps = [all_eps[i - 1] for i in idxs]

    if not chosen_eps:
        print("No valid episodes selected.")
        return 0

    payload = [
        {
            "video_id": ep["id"],
            "title": ep["name"],
            "show_name": detail["name"],
            "season_number": ep["season_number"],
            "episode_number": ep["episode_number"],
            "year": detail.get("year", ""),
            "slug": detail["slug"],
            "stream_url": ep.get("stream_url", ""),
            "quality": quality,
            "subtitle_lang": sub_lang,
        }
        for ep in chosen_eps
    ]
    return run_download_batch(dm, payload)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=f"{__app_name__} CLI v{__version__} — Headless zero-drift HLS downloader for Forja.ma"
    )
    parser.add_argument("--search", type=str, help="Search Forja catalog and print matching titles")
    parser.add_argument("--slug", type=str, help="Show or movie slug to download from")
    parser.add_argument("--all", action="store_true", help="Download all episodes for --slug")
    parser.add_argument("--episodes", type=str, help="Episode indices to download, e.g. '1,2,3' or '1-5'")
    parser.add_argument("--video-id", type=str, help="Direct Forja content/video ID to download")
    parser.add_argument("--url", type=str, help="Pre-signed M3U8 URL (Section 6 browser extension fallback)")
    parser.add_argument("--title", type=str, default="", help="Custom output title for --video-id or --url")
    parser.add_argument("--quality", type=str, default="best", choices=["best", "1080", "720", "360", "180", "worst"])
    parser.add_argument("--sub", type=str, default="none", help="Subtitle language (none, ar, fr, en, tzm, all)")
    parser.add_argument("--lang", type=str, default="ar", choices=["ar", "fr"], help="Catalog language")
    parser.add_argument("--out", type=str, default="", help="Override output download directory")
    parser.add_argument("--workers", type=int, default=0, help="Override parallel segment workers (1-16)")
    args = parser.parse_args()

    setup_logging(console=False)
    config = ConfigManager()
    if args.out:
        config.update({"download_dir": str(Path(args.out).expanduser().resolve())})
    if args.workers:
        config.update({"segment_workers": args.workers})

    api = ForjaAPI()
    dm = DownloadManager(api, config)

    try:
        if args.search:
            res = api.search(args.search, page=1, page_size=24, lang=args.lang)
            items = res.get("items") or []
            if not items:
                print("No results found.")
                return 0
            if res.get("corrected_query"):
                print(f"Smart match used: '{res['corrected_query']}'")
            print_search_results(items)
            return 0

        if args.url:
            return run_download_batch(
                dm,
                [
                    {
                        "video_id": args.video_id or f"url_{int(time.time())}",
                        "title": args.title or "Forja Fallback Video",
                        "stream_url": args.url,
                        "quality": args.quality,
                        "subtitle_lang": args.sub,
                    }
                ],
            )

        if args.video_id:
            return run_download_batch(
                dm,
                [
                    {
                        "video_id": args.video_id,
                        "title": args.title or f"Forja_{args.video_id}",
                        "quality": args.quality,
                        "subtitle_lang": args.sub,
                    }
                ],
            )

        if args.slug:
            detail = api.get_content(args.slug, lang=args.lang)
            if not detail.get("is_series") and detail.get("movie"):
                m = detail["movie"]
                return run_download_batch(
                    dm,
                    [
                        {
                            "video_id": m["id"],
                            "title": detail["name"],
                            "year": detail.get("year", ""),
                            "slug": detail["slug"],
                            "stream_url": m.get("stream_url", ""),
                            "quality": args.quality,
                            "subtitle_lang": args.sub,
                        }
                    ],
                )
            all_eps = [ep for s in detail.get("seasons", []) for ep in s.get("episodes", [])]
            if not all_eps:
                print("No episodes found for slug:", args.slug, file=sys.stderr)
                return 1
            if args.all:
                selected_eps = all_eps
            elif args.episodes:
                idxs = parse_episode_selection(args.episodes, len(all_eps))
                selected_eps = [all_eps[i - 1] for i in idxs]
            else:
                selected_eps = [all_eps[0]]
            payload = [
                {
                    "video_id": ep["id"],
                    "title": ep["name"],
                    "show_name": detail["name"],
                    "season_number": ep["season_number"],
                    "episode_number": ep["episode_number"],
                    "year": detail.get("year", ""),
                    "slug": detail["slug"],
                    "stream_url": ep.get("stream_url", ""),
                    "quality": args.quality,
                    "subtitle_lang": args.sub,
                }
                for ep in selected_eps
            ]
            return run_download_batch(dm, payload)

        return interactive_mode(api, dm, quality=args.quality, sub_lang=args.sub, lang=args.lang)
    finally:
        dm.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
