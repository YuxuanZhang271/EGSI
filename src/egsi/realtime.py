"""Independent, bounded workers for SCOPE inference on MP4 playback."""

from __future__ import annotations

from dataclasses import dataclass
import copy
import math
from pathlib import Path
import queue
import threading
import time


@dataclass(frozen=True)
class _PlaybackRequest:
    video_id: str
    path: Path
    time_s: float
    generation: int
    request_id: int


@dataclass(frozen=True)
class _FramePacket:
    video_id: str
    time_s: float
    generation: int
    sequence: int
    captured_at: float
    frame: object


class RealtimeScope:
    """Decode requested playback frames, then fan out to independent SCOPE workers.

    The browser is the playback clock. Its frame callback submits timestamps to a
    single-slot queue; decode and inference always move toward the newest request
    instead of building a stale-frame backlog.
    """

    def __init__(self, videos, analyzer, *, queue_wait_s: float = 0.25):
        self.videos = videos
        self.analyzer = analyzer
        self.queue_wait_s = queue_wait_s
        self._requests: queue.Queue[_PlaybackRequest] = queue.Queue(maxsize=1)
        self._condition = threading.Condition(threading.RLock())
        self._closed = threading.Event()
        self._threads: list[threading.Thread] = []
        self._generation = 0
        self._request_id = 0
        self._frame_sequence = 0
        self._last_request_at = None
        self._last_requested_time = None
        self._video_id = None
        self._latest_frame: _FramePacket | None = None
        self._started = False
        self._state = {
            "status": "idle",
            "playback": {"video_id": None, "time_s": 0.0, "playing": False},
            "frame_id": 0,
            "visual": None,
            "stage": {
                "status": "waiting",
                "top3": [],
                "samples": 0,
                "history": [],
                "time_s": None,
                "error": None,
            },
            "workers": {
                "decode": {"status": "idle", "error": None},
                "segmentation": {"status": "idle", "error": None},
                "temporal": {"status": "idle", "error": None},
            },
            "updated_monotonic_s": None,
        }

    def start(self):
        with self._condition:
            if self._started:
                return self
            if self._closed.is_set():
                raise RuntimeError("SCOPE playback service is closed.")
            self._started = True
            self._state["status"] = "loading"
            for name in ("decode", "segmentation", "temporal"):
                self._state["workers"][name] = {"status": "loading", "error": None}
            self._threads = [
                threading.Thread(
                    target=self._decode_loop, name="egsi-video-decode", daemon=True
                ),
                threading.Thread(
                    target=self._segmentation_loop,
                    name="egsi-scope-segmentation",
                    daemon=True,
                ),
                threading.Thread(
                    target=self._temporal_loop,
                    name="egsi-scope-temporal",
                    daemon=True,
                ),
            ]
            for thread in self._threads:
                thread.start()
        return self

    def submit(self, video_id: str, time_s: float, *, playing: bool, seeked=False):
        """Publish the current browser playback position without waiting on inference."""
        if type(playing) is not bool or type(seeked) is not bool:
            raise ValueError("playing and seeked must be booleans.")
        if type(time_s) not in (int, float) or not math.isfinite(time_s) or time_s < 0:
            raise ValueError("time_s must be a finite, nonnegative number.")
        path = self.videos.path(video_id)
        now = time.monotonic()
        with self._condition:
            if self._closed.is_set():
                raise RuntimeError("SCOPE playback service is stopping.")
            if not self._started:
                self.start()
            discontinuity = (
                self._video_id != video_id
                or seeked
                or (
                    self._last_requested_time is not None
                    and time_s < self._last_requested_time - 0.05
                )
                or (
                    self._last_request_at is not None
                    and now - self._last_request_at > 2.5
                    and playing
                )
                or (
                    self._last_requested_time is not None
                    and time_s - self._last_requested_time > 2.5
                )
            )
            if discontinuity:
                self._generation += 1
                self._latest_frame = None
                self._state["visual"] = None
                self._state["stage"] = {
                    "status": "waiting",
                    "top3": [],
                    "samples": 0,
                    "history": [],
                    "time_s": None,
                    "error": None,
                }
                self._condition.notify_all()

            self._video_id = video_id
            self._last_request_at = now
            self._last_requested_time = float(time_s)
            self._state["playback"] = {
                "video_id": video_id,
                "time_s": float(time_s),
                "playing": playing,
            }
            self._state["status"] = "running" if playing else "paused"
            self._state["updated_monotonic_s"] = now
            if not playing and not seeked and not discontinuity:
                return {
                    "ok": True,
                    "generation": self._generation,
                    "video_id": video_id,
                    "time_s": float(time_s),
                    "playing": playing,
                }

            self._request_id += 1
            request = _PlaybackRequest(
                video_id, path, float(time_s), self._generation, self._request_id
            )
            self._put_latest(request)
            self._condition.notify_all()
            return {
                "ok": True,
                "generation": self._generation,
                "video_id": video_id,
                "time_s": float(time_s),
                "playing": playing,
            }

    def _put_latest(self, request: _PlaybackRequest):
        try:
            self._requests.put_nowait(request)
            return
        except queue.Full:
            pass
        try:
            self._requests.get_nowait()
        except queue.Empty:
            pass
        try:
            self._requests.put_nowait(request)
        except queue.Full:
            # Another browser request won the race; it is at least as recent.
            pass

    def snapshot(self) -> dict:
        with self._condition:
            state = copy.deepcopy(self._state)
            state["generation"] = self._generation
            state["frame_id"] = self._frame_sequence
            return state

    def close(self):
        if self._closed.is_set():
            return
        self._closed.set()
        with self._condition:
            self._condition.notify_all()
        self._put_latest(
            _PlaybackRequest("", Path(), 0.0, self._generation, self._request_id + 1)
        )
        for thread in self._threads:
            thread.join(timeout=10)
        with self._condition:
            self._state["status"] = "closed"
            for worker in self._state["workers"].values():
                if worker["status"] not in ("error", "unavailable"):
                    worker["status"] = "closed"
            self._condition.notify_all()

    def _set_worker(self, name: str, status: str, error: str | None = None):
        with self._condition:
            self._state["workers"][name] = {"status": status, "error": error}
            if status == "error":
                self._state["status"] = "error"
            elif all(
                worker["status"] in ("ready", "waiting", "closed", "unavailable")
                for worker in self._state["workers"].values()
            ):
                if self._state["status"] == "loading":
                    self._state["status"] = "ready"
            self._state["updated_monotonic_s"] = time.monotonic()
            self._condition.notify_all()

    def _decode_loop(self):
        capture = None
        current_path = None
        try:
            import cv2

            self._set_worker("decode", "ready")
            while not self._closed.is_set():
                try:
                    request = self._requests.get(timeout=self.queue_wait_s)
                except queue.Empty:
                    continue
                if self._closed.is_set():
                    break
                with self._condition:
                    if request.generation != self._generation:
                        continue
                try:
                    if current_path != request.path or capture is None:
                        if capture is not None:
                            capture.release()
                        capture = cv2.VideoCapture(str(request.path))
                        current_path = request.path
                    if not capture.isOpened():
                        raise RuntimeError(f"Could not decode video: {request.path.name}")
                    capture.set(cv2.CAP_PROP_POS_MSEC, request.time_s * 1000)
                    ok, frame = capture.read()
                    if not ok or frame is None:
                        raise RuntimeError(
                            f"Could not decode frame at {request.time_s:.2f}s."
                        )
                    captured_at = time.monotonic()
                    with self._condition:
                        if (
                            self._closed.is_set()
                            or request.generation != self._generation
                        ):
                            continue
                        self._frame_sequence += 1
                        packet = _FramePacket(
                            request.video_id,
                            request.time_s,
                            request.generation,
                            self._frame_sequence,
                            captured_at,
                            frame,
                        )
                        self._latest_frame = packet
                        playback = self._state["playback"]
                        playback["time_s"] = request.time_s
                        self._state["frame_id"] = self._frame_sequence
                        self._state["updated_monotonic_s"] = captured_at
                        self._state["workers"]["decode"] = {
                            "status": "ready",
                            "error": None,
                        }
                        self._condition.notify_all()
                except Exception as error:
                    self._set_worker("decode", "error", str(error))
        except Exception as error:
            self._set_worker("decode", "error", f"{type(error).__name__}: {error}")
        finally:
            if capture is not None:
                capture.release()

    def _wait_for_frame(self, last_sequence: int, last_generation: int):
        with self._condition:
            self._condition.wait_for(
                lambda: self._closed.is_set()
                or self._generation != last_generation
                or (
                    self._latest_frame is not None
                    and self._latest_frame.sequence > last_sequence
                ),
                timeout=self.queue_wait_s,
            )
            if self._closed.is_set():
                return None, self._generation
            if self._generation != last_generation:
                return None, self._generation
            packet = self._latest_frame
            if packet is None or packet.sequence <= last_sequence:
                return None, last_generation
            return packet, last_generation

    def _segmentation_loop(self):
        model_ready = False
        try:
            self.analyzer.load_detector()
            model_ready = True
            self._set_worker("segmentation", "ready")
        except Exception as error:
            self._set_worker(
                "segmentation", "error", f"{type(error).__name__}: {error}"
            )
        last_sequence, generation = 0, -1
        while not self._closed.is_set():
            packet, next_generation = self._wait_for_frame(last_sequence, generation)
            if next_generation != generation:
                generation = next_generation
                last_sequence = 0
            if packet is None:
                continue
            last_sequence = packet.sequence
            if not model_ready:
                continue
            try:
                visual = self.analyzer.inspect_frame(
                    packet.frame,
                    packet.time_s,
                    captured_at=packet.captured_at,
                    flow_enabled=True,
                )
                with self._condition:
                    if (
                        self._closed.is_set()
                        or packet.generation != self._generation
                    ):
                        continue
                    self._state["visual"] = visual
                    self._state["status"] = (
                        "running" if self._state["playback"]["playing"] else "paused"
                    )
                    self._state["workers"]["segmentation"] = {
                        "status": "ready",
                        "error": None,
                    }
                    self._state["updated_monotonic_s"] = time.monotonic()
                    self._condition.notify_all()
            except Exception as error:
                self._set_worker("segmentation", "error", str(error))

    def _temporal_loop(self):
        model_ready = False
        try:
            self.analyzer.load_phase()
            model_ready = True
            self._set_worker("temporal", "ready")
        except Exception as error:
            self._set_worker("temporal", "error", f"{type(error).__name__}: {error}")
        last_sequence, generation = 0, -1
        last_sample_time = None
        next_sample_time = None
        history = []
        while not self._closed.is_set():
            packet, next_generation = self._wait_for_frame(last_sequence, generation)
            if next_generation != generation:
                generation = next_generation
                last_sequence = 0
                last_sample_time = None
                next_sample_time = None
                history = []
                self.analyzer.reset_phase()
                with self._condition:
                    self._state["stage"] = {
                        "status": "waiting",
                        "top3": [],
                        "samples": 0,
                        "history": [],
                        "time_s": None,
                        "error": None,
                    }
            if packet is None:
                continue
            last_sequence = packet.sequence
            if not model_ready:
                continue
            if next_sample_time is not None and packet.time_s + 0.02 < next_sample_time:
                continue
            if (
                last_sample_time is not None
                and packet.time_s - last_sample_time > 2.5
            ):
                self.analyzer.reset_phase()
                last_sample_time = None
                next_sample_time = None
                history = []
            try:
                top3 = self.analyzer.step_phase(packet.frame)
                last_sample_time = packet.time_s
                next_sample_time = packet.time_s + 1.0
                history = (history + [{"time_s": packet.time_s, "top3": top3}])[-120:]
                with self._condition:
                    if (
                        self._closed.is_set()
                        or packet.generation != self._generation
                    ):
                        continue
                    self._state["stage"] = {
                        "status": "ready",
                        "top3": top3,
                        "samples": len(history),
                        "history": history,
                        "time_s": packet.time_s,
                        "error": None,
                    }
                    self._state["workers"]["temporal"] = {
                        "status": "ready",
                        "error": None,
                    }
                    self._state["updated_monotonic_s"] = time.monotonic()
                    self._condition.notify_all()
            except Exception as error:
                self._set_worker("temporal", "error", str(error))
