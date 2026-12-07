"""Multi-threaded native HLS downloader, FFmpeg remuxer, and download queue manager."""

from __future__ import annotations

import concurrent.futures
import json
import os
import platform
import queue
import re
import shutil
import subprocess
import threading
import time
import uuid
from collections import deque
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Deque, Dict, List, Optional, Tuple

from .api import ForjaAPI, build_session
from .config import CONFIG_DIR, HISTORY_FILE, ConfigManager, find_ffmpeg
from .logger import get_logger

logger = get_logger("Forja.Downloader")

LANG_TO_ISO639_2 = {
    "ar": "ara",
    "fr": "fra",
    "en": "eng",
    "es": "spa",
    "de": "deu",
    "it": "ita",
    "nl": "nld",
    "tzm": "ber",
}


def sanitize_filename(name: str, max_len: int = 120) -> str:
    """Create a cross-platform safe filename while keeping Arabic/French characters."""
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", str(name or ""))
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    if not cleaned:
        cleaned = "forja_video"
    if len(cleaned) > max_len:
        cleaned = cleaned[:max_len].rstrip(" .")
    return cleaned


def vtt_to_srt(vtt_text: str) -> str:
    """Convert WebVTT subtitle text into standard SubRip (.srt) format."""
    text = vtt_text.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")
    blocks = re.split(r"\n{2,}", text.strip())
    srt_blocks: List[str] = []
    cue_idx = 1

    for block in blocks:
        lines = [ln for ln in block.split("\n") if ln.strip() != ""]
        if not lines:
            continue
        header = lines[0].strip().upper()
        if header.startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
            continue

        # Find timestamp line
        ts_idx = -1
        for idx, ln in enumerate(lines):
            if "-->" in ln:
                ts_idx = idx
                break
        if ts_idx == -1:
            continue

        ts_line = lines[ts_idx].strip()
        # Strip WebVTT cue settings after end timestamp (e.g. align:center position:50%)
        parts = ts_line.split("-->")
        if len(parts) != 2:
            continue
        start_ts = _normalize_vtt_ts(parts[0].strip())
        end_ts = _normalize_vtt_ts(parts[1].strip().split()[0])
        payload = "\n".join(lines[ts_idx + 1 :]).strip()
        # Remove basic VTT inline tags like <c.color> while keeping text
        payload = re.sub(r"</?c[^>]*>", "", payload)
        if not payload:
            continue

        srt_blocks.append(f"{cue_idx}\n{start_ts} --> {end_ts}\n{payload}")
        cue_idx += 1

    return "\n\n".join(srt_blocks) + ("\n" if srt_blocks else "")


def _normalize_vtt_ts(ts: str) -> str:
    """Ensure HH:MM:SS,mmm timestamp format for SRT."""
    ts = ts.replace(".", ",")
    if "," not in ts:
        ts += ",000"
    main, ms = ts.split(",", 1)
    ms = (ms + "000")[:3]
    parts = main.split(":")
    if len(parts) == 2:
        return f"00:{int(parts[0]):02d}:{int(parts[1]):02d},{ms}"
    if len(parts) == 3:
        return f"{int(parts[0]):02d}:{int(parts[1]):02d}:{int(parts[2]):02d},{ms}"
    return f"00:00:00,{ms}"


def open_path_in_os(path: str, reveal_folder: bool = False) -> bool:
    """Open a downloaded file or its containing folder in the native OS file manager."""
    target = Path(path)
    if reveal_folder:
        target = target.parent if target.is_file() or not target.exists() else target
    if not target.exists():
        # Walk up to existing parent if needed
        if target.parent.exists():
            target = target.parent
        else:
            return False

    system = platform.system().lower()
    try:
        if system == "windows":
            if reveal_folder and Path(path).is_file():
                subprocess.Popen(["explorer", "/select,", str(Path(path))])
            else:
                os.startfile(str(target))  # type: ignore[attr-defined]
        elif system == "darwin":
            if reveal_folder and Path(path).is_file():
                subprocess.Popen(["open", "-R", str(Path(path))])
            else:
                subprocess.Popen(["open", str(target)])
        else:
            subprocess.Popen(
                ["xdg-open", str(target)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        return True
    except Exception:
        return False


def _select_variant(variants: List[Dict[str, Any]], quality: str) -> Dict[str, Any]:
    if not variants:
        raise RuntimeError("No playable HLS video variants found in playlist.")
    q = (quality or "best").strip().lower()
    if q in ("best", "max", "auto", ""):
        return variants[0]
    if q == "worst":
        return variants[-1]
    target_h = int(re.sub(r"\D", "", q) or 0)
    if target_h <= 0:
        return variants[0]
    # Variants are sorted descending by height
    for v in variants:
        if v.get("height", 0) and v["height"] <= target_h:
            return v
    return variants[-1]


@dataclass
class DownloadTask:
    id: str
    video_id: str
    title: str
    show_name: str = ""
    season_number: int = 0
    episode_number: int = 0
    year: str = ""
    thumb: str = ""
    slug: str = ""
    stream_url: str = ""
    quality: str = "best"
    subtitle_lang: str = "none"
    selected_quality: str = ""
    status: str = "queued"  # queued, resolving, downloading, remuxing, paused, completed, failed, cancelled
    phase_detail: str = ""
    progress: float = 0.0
    segments_done: int = 0
    segments_total: int = 0
    bytes_downloaded: int = 0
    estimated_total_bytes: int = 0
    speed_bps: float = 0.0
    eta_seconds: Optional[int] = None
    output_path: str = ""
    subtitle_paths: List[str] = field(default_factory=list)
    file_size_bytes: int = 0
    error: str = ""
    created_at: float = field(default_factory=time.time)
    completed_at: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class _CancelledError(Exception):
    pass


class DownloadManager:
    """Manages queued, active, paused, and completed Forja HLS downloads."""

    def __init__(self, api: ForjaAPI, config: ConfigManager) -> None:
        self.api = api
        self.config = config
        self._lock = threading.RLock()
        self._tasks: Dict[str, DownloadTask] = {}
        self._order: List[str] = []  # newest first
        self._pause_events: Dict[str, threading.Event] = {}
        self._cancel_flags: Dict[str, threading.Event] = {}
        self._active_ids: set[str] = set()
        self._subscribers: List[queue.Queue] = []
        self._last_broadcast: Dict[str, float] = {}
        self._shutdown = threading.Event()
        self._wake_scheduler = threading.Event()

        self._load_history()
        self._scheduler_thread = threading.Thread(
            target=self._scheduler_loop,
            name="forja-download-scheduler",
            daemon=True,
        )
        self._scheduler_thread.start()

    # --- Event Subscription (for real-time UI SSE updates) ---

    def subscribe(self) -> queue.Queue:
        q: queue.Queue = queue.Queue(maxsize=100)
        with self._lock:
            self._subscribers.append(q)
        return q

    def unsubscribe(self, q: queue.Queue) -> None:
        with self._lock:
            if q in self._subscribers:
                self._subscribers.remove(q)

    def _emit(self, event_type: str, payload: Any, throttle_key: Optional[str] = None) -> None:
        now = time.monotonic()
        if throttle_key is not None:
            last = self._last_broadcast.get(throttle_key, 0.0)
            if now - last < 0.25:
                return
            self._last_broadcast[throttle_key] = now

        msg = {"event": event_type, "data": payload}
        with self._lock:
            dead = []
            for q in self._subscribers:
                try:
                    q.put_nowait(msg)
                except queue.Full:
                    try:
                        q.get_nowait()
                        q.put_nowait(msg)
                    except Exception:
                        dead.append(q)
            for q in dead:
                if q in self._subscribers:
                    self._subscribers.remove(q)

    # --- History Persistence ---

    def _load_history(self) -> None:
        if not HISTORY_FILE.is_file():
            return
        try:
            items = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
            if not isinstance(items, list):
                return
            for raw in items[:200]:
                if not isinstance(raw, dict) or not raw.get("id"):
                    continue
                status = raw.get("status", "completed")
                # Anything left mid-flight from a prior crash becomes failed/paused so user can retry
                if status in ("queued", "resolving", "downloading", "remuxing"):
                    status = "failed"
                    raw["error"] = "Interrupted when app closed — click Retry to resume"
                raw["status"] = status
                raw["speed_bps"] = 0.0
                raw["eta_seconds"] = None
                valid_fields = {f.name for f in DownloadTask.__dataclass_fields__.values()}
                filtered = {k: v for k, v in raw.items() if k in valid_fields}
                task = DownloadTask(**filtered)
                self._tasks[task.id] = task
                self._order.append(task.id)
        except Exception:
            pass

    def _save_history(self) -> None:
        try:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            with self._lock:
                snapshot = [self._tasks[tid].to_dict() for tid in self._order[:200] if tid in self._tasks]
            HISTORY_FILE.write_text(
                json.dumps(snapshot, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except Exception:
            pass

    # --- Public Queue Controls ---

    def list_tasks(self) -> List[Dict[str, Any]]:
        with self._lock:
            return [self._tasks[tid].to_dict() for tid in self._order if tid in self._tasks]

    def get_summary(self) -> Dict[str, Any]:
        with self._lock:
            tasks = [self._tasks[tid] for tid in self._order if tid in self._tasks]
            active = sum(1 for t in tasks if t.status in ("resolving", "downloading", "remuxing"))
            queued = sum(1 for t in tasks if t.status == "queued")
            paused = sum(1 for t in tasks if t.status == "paused")
            completed = sum(1 for t in tasks if t.status == "completed")
            failed = sum(1 for t in tasks if t.status == "failed")
            total_speed = sum(t.speed_bps for t in tasks if t.status == "downloading")
            return {
                "active": active,
                "queued": queued,
                "paused": paused,
                "completed": completed,
                "failed": failed,
                "total_speed_bps": total_speed,
                "ffmpeg_available": bool(find_ffmpeg()),
            }

    def enqueue(self, item: Dict[str, Any]) -> DownloadTask:
        cfg = self.config.get_all()
        task_id = uuid.uuid4().hex[:12]
        video_id = str(item.get("video_id") or item.get("id") or "")
        if not video_id:
            raise ValueError("Missing video_id")

        title = str(item.get("title") or item.get("name") or f"Forja {video_id}").strip()
        show_name = str(item.get("show_name") or "").strip()
        season_num = int(item.get("season_number") or 0)
        ep_num = int(item.get("episode_number") or 0)
        year = str(item.get("year") or "").strip()
        quality = str(item.get("quality") or cfg.get("default_quality") or "best")
        sub_lang = str(item.get("subtitle_lang") or cfg.get("subtitle_lang") or "none")

        output_path = self._build_output_path(
            title=title,
            show_name=show_name,
            season_number=season_num,
            episode_number=ep_num,
            year=year,
            quality=quality,
        )

        task = DownloadTask(
            id=task_id,
            video_id=video_id,
            title=title,
            show_name=show_name,
            season_number=season_num,
            episode_number=ep_num,
            year=year,
            thumb=str(item.get("thumb") or ""),
            slug=str(item.get("slug") or ""),
            stream_url=str(item.get("stream_url") or ""),
            quality=quality,
            subtitle_lang=sub_lang,
            status="queued",
            phase_detail="Queued",
            output_path=str(output_path),
        )

        with self._lock:
            self._tasks[task.id] = task
            self._order.insert(0, task.id)
            pause_ev = threading.Event()
            pause_ev.set()  # set = running, cleared = paused
            self._pause_events[task.id] = pause_ev
            self._cancel_flags[task.id] = threading.Event()

        self._save_history()
        self._emit("task_update", task.to_dict())
        self._emit("summary", self.get_summary())
        self._wake_scheduler.set()
        return task

    def enqueue_batch(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        created = []
        # Enqueue in reverse so episode 1 starts first while order displays nicely
        for item in items:
            t = self.enqueue(item)
            created.append(t.to_dict())
        return created

    def pause(self, task_id: str) -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if not task or task.status not in ("queued", "resolving", "downloading"):
                return False
            ev = self._pause_events.get(task_id)
            if ev:
                ev.clear()
            task.status = "paused"
            task.speed_bps = 0.0
            task.eta_seconds = None
            task.phase_detail = "Paused"
        self._emit("task_update", task.to_dict())
        self._emit("summary", self.get_summary())
        return True

    def resume(self, task_id: str) -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if not task or task.status != "paused":
                return False
            ev = self._pause_events.get(task_id)
            if task_id in self._active_ids and ev:
                task.status = "downloading"
                task.phase_detail = "Resuming..."
                ev.set()
            else:
                task.status = "queued"
                task.phase_detail = "Queued"
                if ev:
                    ev.set()
                self._wake_scheduler.set()
        self._emit("task_update", task.to_dict())
        self._emit("summary", self.get_summary())
        return True

    def cancel(self, task_id: str) -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if not task or task.status in ("completed", "cancelled"):
                return False
            cancel_ev = self._cancel_flags.get(task_id)
            if cancel_ev:
                cancel_ev.set()
            pause_ev = self._pause_events.get(task_id)
            if pause_ev:
                pause_ev.set()
            task.status = "cancelled"
            task.speed_bps = 0.0
            task.eta_seconds = None
            task.phase_detail = "Cancelled"
            tmp_dir = self._tmp_dir_for(task)
        if task_id not in self._active_ids and tmp_dir.exists():
            shutil.rmtree(tmp_dir, ignore_errors=True)
        self._save_history()
        self._emit("task_update", task.to_dict())
        self._emit("summary", self.get_summary())
        return True

    def retry(self, task_id: str) -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if not task or task.status not in ("failed", "cancelled"):
                return False
            task.status = "queued"
            task.error = ""
            task.phase_detail = "Queued"
            task.speed_bps = 0.0
            task.eta_seconds = None
            pause_ev = threading.Event()
            pause_ev.set()
            self._pause_events[task_id] = pause_ev
            self._cancel_flags[task_id] = threading.Event()
        self._save_history()
        self._emit("task_update", task.to_dict())
        self._emit("summary", self.get_summary())
        self._wake_scheduler.set()
        return True

    def remove(self, task_id: str) -> bool:
        self.cancel(task_id)
        with self._lock:
            task = self._tasks.pop(task_id, None)
            if task_id in self._order:
                self._order.remove(task_id)
            self._pause_events.pop(task_id, None)
            self._cancel_flags.pop(task_id, None)
        if task:
            self._save_history()
            self._emit("task_removed", {"id": task_id})
            self._emit("summary", self.get_summary())
            return True
        return False

    def clear_finished(self) -> int:
        removed = 0
        with self._lock:
            to_remove = [
                tid
                for tid in list(self._order)
                if tid in self._tasks
                and self._tasks[tid].status in ("completed", "cancelled", "failed")
            ]
            for tid in to_remove:
                self._tasks.pop(tid, None)
                self._order.remove(tid)
                self._pause_events.pop(tid, None)
                self._cancel_flags.pop(tid, None)
                removed += 1
        if removed:
            self._save_history()
            self._emit("tasks_reset", self.list_tasks())
            self._emit("summary", self.get_summary())
        return removed

    def shutdown(self) -> None:
        self._shutdown.set()
        self._wake_scheduler.set()
        with self._lock:
            for ev in self._cancel_flags.values():
                ev.set()
            for ev in self._pause_events.values():
                ev.set()

    # --- Internal Path Helpers ---

    def _build_output_path(
        self,
        title: str,
        show_name: str,
        season_number: int,
        episode_number: int,
        year: str,
        quality: str,
    ) -> Path:
        cfg = self.config.get_all()
        base_dir = Path(cfg.get("download_dir") or Path.home() / "Downloads" / "Forja")
        organize = bool(cfg.get("organize_by_show", True))

        if show_name and season_number > 0:
            safe_show = sanitize_filename(show_name, max_len=80)
            target_dir = base_dir / safe_show / f"Saison {season_number:02d}" if organize else base_dir
            safe_ep = sanitize_filename(title, max_len=90)
            ep_tag = f"S{season_number:02d}E{episode_number:02d}"
            # Avoid duplicating show name if episode title already includes it
            if safe_show.lower() in safe_ep.lower():
                fname = f"{ep_tag} - {safe_ep}"
            else:
                fname = f"{safe_show} - {ep_tag} - {safe_ep}"
        else:
            target_dir = base_dir
            safe_title = sanitize_filename(title, max_len=100)
            if year and year not in safe_title:
                fname = f"{safe_title} ({year})"
            else:
                fname = safe_title

        target_dir.mkdir(parents=True, exist_ok=True)
        out = target_dir / f"{fname}.mp4"
        # Avoid silently overwriting an existing unrelated file when enqueuing
        counter = 2
        while out.exists():
            out = target_dir / f"{fname} ({counter}).mp4"
            counter += 1
        return out

    @staticmethod
    def _tmp_dir_for(task: DownloadTask) -> Path:
        out_path = Path(task.output_path)
        return out_path.parent / f".forja_tmp_{task.id}"

    # --- Scheduler & Execution ---

    def _scheduler_loop(self) -> None:
        while not self._shutdown.is_set():
            self._wake_scheduler.wait(timeout=0.5)
            self._wake_scheduler.clear()
            if self._shutdown.is_set():
                break

            max_conc = int(self.config.get("max_concurrent_downloads", 2) or 2)
            while not self._shutdown.is_set():
                next_tid: Optional[str] = None
                with self._lock:
                    if len(self._active_ids) >= max_conc:
                        break
                    # Pick oldest queued task (bottom of _order list) so batches download Ep 1 -> Ep N!
                    for tid in reversed(self._order):
                        t = self._tasks.get(tid)
                        if t and t.status == "queued" and tid not in self._active_ids:
                            next_tid = tid
                            self._active_ids.add(tid)
                            t.status = "resolving"
                            t.phase_detail = "Signing stream..."
                            break
                if not next_tid:
                    break
                worker = threading.Thread(
                    target=self._run_task,
                    args=(next_tid,),
                    name=f"forja-dl-{next_tid}",
                    daemon=True,
                )
                worker.start()

    def _check_control(self, task_id: str) -> None:
        cancel_ev = self._cancel_flags.get(task_id)
        if self._shutdown.is_set() or (cancel_ev and cancel_ev.is_set()):
            raise _CancelledError()
        pause_ev = self._pause_events.get(task_id)
        if pause_ev and not pause_ev.is_set():
            pause_ev.wait()
            if self._shutdown.is_set() or (cancel_ev and cancel_ev.is_set()):
                raise _CancelledError()

    def _run_task(self, task_id: str) -> None:
        with self._lock:
            task = self._tasks.get(task_id)
        if not task:
            return

        tmp_dir = self._tmp_dir_for(task)
        dl_session = build_session(pool_maxsize=24)

        try:
            self._emit("task_update", task.to_dict())
            self._emit("summary", self.get_summary())
            self._check_control(task_id)

            ffmpeg_bin = find_ffmpeg()
            if not ffmpeg_bin:
                raise RuntimeError(
                    "FFmpeg was not found. Please install FFmpeg (or use the standalone build) to save MP4 files."
                )

            # 1. Resolve stream & pick variant
            logger.info(f"Download started [{task.id}]: '{task.title}' (video={task.video_id}, quality={task.quality})")
            stream_info = self.api.resolve_stream(task.video_id, task.stream_url or None)
            self._check_control(task_id)

            variant = _select_variant(stream_info["variants"], task.quality)
            token_query = stream_info.get("token_query") or ""
            task.selected_quality = variant.get("label") or task.quality

            # Find separate audio track if referenced by variant
            audio_track: Optional[Dict[str, Any]] = None
            audio_group = variant.get("audio_group") or ""
            if audio_group and stream_info.get("audio_tracks"):
                matching = [
                    a for a in stream_info["audio_tracks"] if a.get("group_id") == audio_group
                ]
                if not matching:
                    matching = stream_info["audio_tracks"]
                defaults = [a for a in matching if a.get("default")]
                audio_track = defaults[0] if defaults else matching[0]

            # 2. Fetch media playlists for video (and optional separate audio)
            video_media = self.api.fetch_media_playlist(variant["uri"], token_query)
            video_segments = video_media["segments"]
            if not video_segments:
                raise RuntimeError("No video segments found in HLS playlist.")
            if video_media.get("encryption"):
                raise RuntimeError(
                    f"Unsupported encrypted HLS stream ({video_media['encryption'].get('method')})."
                )

            audio_segments: List[Dict[str, Any]] = []
            audio_init_map: Optional[str] = None
            if audio_track and audio_track.get("uri"):
                audio_media = self.api.fetch_media_playlist(audio_track["uri"], token_query)
                audio_segments = audio_media["segments"]
                audio_init_map = audio_media.get("init_map_url")

            tmp_dir.mkdir(parents=True, exist_ok=True)
            video_init_map = video_media.get("init_map_url")

            # Build download job list
            jobs: List[Tuple[str, Path]] = []
            if video_init_map:
                jobs.append((video_init_map, tmp_dir / "v_init.bin"))
            for seg in video_segments:
                jobs.append((seg["url"], tmp_dir / f"v_{seg['index']:05d}.ts"))
            if audio_init_map:
                jobs.append((audio_init_map, tmp_dir / "a_init.bin"))
            for seg in audio_segments:
                jobs.append((seg["url"], tmp_dir / f"a_{seg['index']:05d}.ts"))

            task.segments_total = len(jobs)
            task.segments_done = 0
            task.bytes_downloaded = 0
            task.status = "downloading"
            task.phase_detail = f"Downloading {task.selected_quality} (0/{len(jobs)})"
            self._emit("task_update", task.to_dict())
            self._emit("summary", self.get_summary())

            # 3. Parallel segment downloader with smooth speed/ETA calculation
            workers = int(self.config.get("segment_workers", 8) or 8)
            progress_lock = threading.Lock()
            speed_samples: Deque[Tuple[float, int]] = deque()

            def record_progress(nbytes: int, counted_segment: bool = False) -> None:
                now = time.monotonic()
                with progress_lock:
                    if nbytes > 0:
                        task.bytes_downloaded += nbytes
                        speed_samples.append((now, nbytes))
                    if counted_segment:
                        task.segments_done += 1
                    # Keep 3.5-second rolling window for smooth speed
                    cutoff = now - 3.5
                    while speed_samples and speed_samples[0][0] < cutoff:
                        speed_samples.popleft()
                    if speed_samples:
                        window = max(0.35, now - speed_samples[0][0])
                        total_w_bytes = sum(b for _, b in speed_samples)
                        task.speed_bps = total_w_bytes / window
                    else:
                        task.speed_bps = 0.0

                    if task.segments_total > 0:
                        # Reserve 95% for downloading, final 5% for subtitles + remuxing
                        ratio = task.segments_done / task.segments_total
                        task.progress = round(min(95.0, ratio * 95.0), 1)
                        if task.segments_done > 0:
                            avg_seg = task.bytes_downloaded / task.segments_done
                            task.estimated_total_bytes = int(avg_seg * task.segments_total)
                            remaining_bytes = max(0, task.estimated_total_bytes - task.bytes_downloaded)
                            if task.speed_bps > 1024:
                                task.eta_seconds = int(remaining_bytes / task.speed_bps)
                            else:
                                task.eta_seconds = None
                    task.phase_detail = (
                        f"Downloading {task.selected_quality} "
                        f"({task.segments_done}/{task.segments_total})"
                    )
                self._emit("task_update", task.to_dict(), throttle_key=task_id)
                self._emit("summary", self.get_summary(), throttle_key="__summary__")

            def download_one(job: Tuple[str, Path]) -> None:
                url, dest = job
                self._check_control(task_id)
                if dest.is_file() and dest.stat().st_size > 0:
                    record_progress(dest.stat().st_size, counted_segment=True)
                    return

                part = dest.with_suffix(dest.suffix + ".part")
                last_err: Optional[Exception] = None
                for attempt in range(4):
                    self._check_control(task_id)
                    try:
                        with dl_session.get(url, stream=True, timeout=(10, 30)) as resp:
                            resp.raise_for_status()
                            with open(part, "wb") as fp:
                                for chunk in resp.iter_content(chunk_size=65536):
                                    self._check_control(task_id)
                                    if chunk:
                                        fp.write(chunk)
                                        record_progress(len(chunk), counted_segment=False)
                        os.replace(part, dest)
                        record_progress(0, counted_segment=True)
                        return
                    except _CancelledError:
                        if part.exists():
                            part.unlink(missing_ok=True)
                        raise
                    except Exception as exc:
                        last_err = exc
                        if part.exists():
                            part.unlink(missing_ok=True)
                        time.sleep(0.5 * (attempt + 1))

                raise RuntimeError(f"Segment failed after retries ({dest.name}): {last_err}")

            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                futures = [pool.submit(download_one, job) for job in jobs]
                for fut in concurrent.futures.as_completed(futures):
                    # Propagate any exception immediately
                    fut.result()

            self._check_control(task_id)

            # 4. Download optional subtitles
            downloaded_subs: List[Tuple[str, Path]] = []
            if task.subtitle_lang and task.subtitle_lang != "none" and stream_info.get("subtitle_tracks"):
                task.phase_detail = "Downloading subtitles..."
                task.progress = 96.0
                self._emit("task_update", task.to_dict())
                downloaded_subs = self._download_subtitles(
                    dl_session=dl_session,
                    subtitle_tracks=stream_info["subtitle_tracks"],
                    wanted=task.subtitle_lang,
                    token_query=token_query,
                    tmp_dir=tmp_dir,
                    output_mp4=Path(task.output_path),
                )

            self._check_control(task_id)

            # 5. Remux cleanly into MP4 using FFmpeg (-c copy, zero quality loss)
            task.status = "remuxing"
            task.speed_bps = 0.0
            task.eta_seconds = 0
            task.progress = 97.5
            task.phase_detail = "Remuxing MP4..."
            self._emit("task_update", task.to_dict())
            self._emit("summary", self.get_summary())

            out_path = Path(task.output_path)
            out_path.parent.mkdir(parents=True, exist_ok=True)

            self._remux_to_mp4(
                ffmpeg_bin=ffmpeg_bin,
                tmp_dir=tmp_dir,
                video_segments=video_segments,
                audio_segments=audio_segments,
                has_video_init=bool(video_init_map),
                has_audio_init=bool(audio_init_map),
                subtitles=downloaded_subs if self.config.get("embed_subtitles", True) else [],
                output_mp4=out_path,
            )

            # Save sidecar .srt files next to MP4 if enabled
            saved_sub_paths: List[str] = []
            if downloaded_subs and self.config.get("save_subtitle_file", True):
                for lang_code, srt_tmp in downloaded_subs:
                    sidecar = out_path.with_suffix(f".{lang_code}.srt")
                    shutil.copy2(srt_tmp, sidecar)
                    saved_sub_paths.append(str(sidecar))

            # Cleanup temp segment directory
            shutil.rmtree(tmp_dir, ignore_errors=True)

            task.subtitle_paths = saved_sub_paths
            task.file_size_bytes = out_path.stat().st_size if out_path.is_file() else 0
            task.progress = 100.0
            task.status = "completed"
            task.phase_detail = "Completed"
            task.completed_at = time.time()
            task.error = ""
            logger.info(
                f"Download completed [{task.id}]: '{task.title}' ({task.selected_quality}, "
                f"{task.file_size_bytes / (1024 * 1024):.1f} MB) -> {out_path}"
            )

        except _CancelledError:
            logger.info(f"Download cancelled [{task.id}]: '{task.title}'")
            with self._lock:
                task.status = "cancelled"
                task.speed_bps = 0.0
                task.eta_seconds = None
                task.phase_detail = "Cancelled"
            shutil.rmtree(tmp_dir, ignore_errors=True)
        except Exception as exc:
            logger.error(f"Download failed [{task.id}]: '{task.title}' -> {exc}")
            with self._lock:
                task.status = "failed"
                task.speed_bps = 0.0
                task.eta_seconds = None
                task.error = str(exc)
                task.phase_detail = "Failed"
        finally:
            dl_session.close()
            with self._lock:
                self._active_ids.discard(task_id)
            self._save_history()
            self._emit("task_update", task.to_dict())
            self._emit("summary", self.get_summary())
            self._wake_scheduler.set()

    def _download_subtitles(
        self,
        dl_session: Any,
        subtitle_tracks: List[Dict[str, Any]],
        wanted: str,
        token_query: str,
        tmp_dir: Path,
        output_mp4: Path,
    ) -> List[Tuple[str, Path]]:
        results: List[Tuple[str, Path]] = []
        wanted_lower = wanted.strip().lower()
        selected = []
        for tr in subtitle_tracks:
            lang = (tr.get("language") or tr.get("name") or "und").lower()
            if wanted_lower == "all" or lang == wanted_lower:
                selected.append((lang, tr))

        for lang, tr in selected:
            try:
                sub_media = self.api.fetch_media_playlist(tr["uri"], token_query)
                vtt_chunks: List[str] = []
                for seg in sub_media["segments"]:
                    r = dl_session.get(seg["url"], timeout=(8, 20))
                    if r.status_code == 200 and r.text.strip():
                        vtt_chunks.append(r.text)
                if not vtt_chunks:
                    continue
                srt_text = vtt_to_srt("\n\n".join(vtt_chunks))
                if srt_text.strip():
                    srt_path = tmp_dir / f"sub_{lang}.srt"
                    srt_path.write_text(srt_text, encoding="utf-8")
                    results.append((lang, srt_path))
            except Exception:
                continue
        return results

    @staticmethod
    def _write_local_m3u8(
        path: Path,
        prefix: str,
        segments: List[Dict[str, Any]],
    ) -> None:
        max_dur = max((int(seg.get("duration") or 10) + 1 for seg in segments), default=10)
        lines = [
            "#EXTM3U",
            "#EXT-X-VERSION:3",
            f"#EXT-X-TARGETDURATION:{max_dur}",
            "#EXT-X-MEDIA-SEQUENCE:0",
            "#EXT-X-PLAYLIST-TYPE:VOD",
        ]
        for i, seg in enumerate(segments):
            if seg.get("discontinuity"):
                lines.append("#EXT-X-DISCONTINUITY")
            dur = float(seg.get("duration") or 8.0)
            lines.append(f"#EXTINF:{dur:.6f},")
            lines.append(f"{prefix}_{i:05d}.ts")
        lines.append("#EXT-X-ENDLIST")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    @staticmethod
    def _remux_to_mp4(
        ffmpeg_bin: str,
        tmp_dir: Path,
        video_segments: List[Dict[str, Any]],
        audio_segments: List[Dict[str, Any]],
        has_video_init: bool,
        has_audio_init: bool,
        subtitles: List[Tuple[str, Path]],
        output_mp4: Path,
    ) -> None:
        cmd: List[str] = [ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error"]
        input_idx = 0

        # Video input: use local HLS playlist (-f hls) to preserve exact MPEG-TS PTS timestamps
        # without the per-segment duration-underestimation drift caused by FFmpeg's -f concat demuxer.
        if has_video_init:
            merged_v = tmp_dir / "video_merged.mp4"
            with open(merged_v, "wb") as out_fp:
                out_fp.write((tmp_dir / "v_init.bin").read_bytes())
                for i in range(len(video_segments)):
                    out_fp.write((tmp_dir / f"v_{i:05d}.ts").read_bytes())
            cmd.extend(["-i", str(merged_v)])
        else:
            v_m3u8 = tmp_dir / "video.m3u8"
            DownloadManager._write_local_m3u8(v_m3u8, "v", video_segments)
            cmd.extend([
                "-protocol_whitelist", "file,crypto,data",
                "-allowed_extensions", "ALL",
                "-f", "hls",
                "-i", str(v_m3u8),
            ])
        video_in = input_idx
        input_idx += 1

        # Optional separate audio input via local HLS playlist (eliminates ~120ms/segment AAC drift)
        audio_in: Optional[int] = None
        if audio_segments:
            if has_audio_init:
                merged_a = tmp_dir / "audio_merged.mp4"
                with open(merged_a, "wb") as out_fp:
                    out_fp.write((tmp_dir / "a_init.bin").read_bytes())
                    for i in range(len(audio_segments)):
                        out_fp.write((tmp_dir / f"a_{i:05d}.ts").read_bytes())
                cmd.extend(["-i", str(merged_a)])
            else:
                a_m3u8 = tmp_dir / "audio.m3u8"
                DownloadManager._write_local_m3u8(a_m3u8, "a", audio_segments)
                cmd.extend([
                    "-protocol_whitelist", "file,crypto,data",
                    "-allowed_extensions", "ALL",
                    "-f", "hls",
                    "-i", str(a_m3u8),
                ])
            audio_in = input_idx
            input_idx += 1

        # Optional subtitle inputs
        sub_inputs: List[Tuple[str, int]] = []
        for lang_code, srt_path in subtitles:
            cmd.extend(["-i", str(srt_path)])
            sub_inputs.append((lang_code, input_idx))
            input_idx += 1

        # Stream mapping
        if audio_in is not None:
            cmd.extend(["-map", f"{video_in}:v:0", "-map", f"{audio_in}:a:0"])
        else:
            cmd.extend(["-map", f"{video_in}:v:0", "-map", f"{video_in}:a:0?"])

        for idx, (lang_code, s_in) in enumerate(sub_inputs):
            cmd.extend(["-map", f"{s_in}:0"])
            iso = LANG_TO_ISO639_2.get(lang_code, "und")
            cmd.extend([f"-metadata:s:s:{idx}", f"language={iso}"])
            cmd.extend([f"-metadata:s:s:{idx}", f"title={lang_code.upper()}"])

        cmd.extend(["-c:v", "copy", "-c:a", "copy"])
        if sub_inputs:
            cmd.extend(["-c:s", "mov_text"])
        cmd.extend(["-movflags", "+faststart", str(output_mp4)])

        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            creationflags=creationflags,
        )
        if proc.returncode != 0 or not output_mp4.is_file():
            err = (proc.stderr or proc.stdout or "Unknown ffmpeg error").strip()
            raise RuntimeError(f"FFmpeg remux failed: {err[:300]}")
