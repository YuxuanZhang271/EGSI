"""Passive real-time microphone ASR and task recognition for EGSI."""

from __future__ import annotations

import asyncio
from collections import deque
import copy
import sys
import threading
import time
import traceback
from pathlib import Path

from .voice_mapping import task_for
from .voice_stop import has_stop_word


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_VOICE_CONFIG = ROOT / "config" / "voice.json"
SDK_SOURCE = ROOT / "vendor" / "streamingcommand_sdk" / "src"
TASK_NAMES = (
    "Stop",
    "Go forward",
    "Go backward",
    "Zoom in",
    "Zoom out",
    "Look up",
    "Look down",
    "Look left",
    "Look right",
    "Rotate left",
    "Rotate right",
    "Bird-eye view",
    "Reset",
    "Clean lens",
    "Spray water",
    "Spray air",
    "Tracking",
)


class SpeechService:
    """Own a persistent StreamingCommand session on a dedicated asyncio thread.

    The CRF SDK is retained as a vendored dependency, but its hardware task
    dispatch adapter is deliberately not reused. EGSI only publishes recognized
    text, task slots, and Stop detections as non-executable observations.
    """

    def __init__(
        self,
        config_path: str | Path = DEFAULT_VOICE_CONFIG,
        device: str | int | None = None,
        model_device: str | None = None,
        *,
        enabled: bool = True,
    ):
        self.config_path = Path(config_path).expanduser().resolve()
        self.device = (
            int(device)
            if isinstance(device, str) and device.strip().isdigit()
            else device
        )
        self.model_device = model_device
        self.enabled = bool(enabled)
        self._lock = threading.RLock()
        self._events = deque(maxlen=400)
        self._sequence = 0
        self._status = "idle" if self.enabled else "unavailable"
        self._error = None
        self._info = None
        self._thread = None
        self._loop = None
        self._stop_event = None
        self._closed = False

    def start(self):
        with self._lock:
            if not self.enabled or self._thread is not None:
                return self
            if self._closed:
                raise RuntimeError("Speech service is closed.")
            self._status = "loading"
            self._thread = threading.Thread(
                target=self._run, name="egsi-live-speech", daemon=True
            )
            self._thread.start()
        return self

    def snapshot(self, after: int = 0) -> dict:
        with self._lock:
            return {
                "enabled": self.enabled,
                "status": self._status,
                "error": self._error,
                "sequence": self._sequence,
                "models": copy.deepcopy(self._info),
                "events": copy.deepcopy(
                    [event for event in self._events if event["sequence"] > after]
                ),
                "execution_authorized": False,
            }

    def _publish(self, event: dict):
        row = copy.deepcopy(event)
        kind = row.get("type")
        source = row.get("source")
        slots = row.get("slots") if isinstance(row.get("slots"), dict) else {}
        task_id = None
        stop_path = None
        candidate_task_id = None

        if kind in ("transcript.partial", "transcript.final") and has_stop_word(
            row.get("text")
        ):
            task_id, stop_path = 0, "text"
        elif kind in ("command.partial", "command.final", "command.feedback") and slots:
            try:
                candidate_task_id = task_for(slots)
                executable = (
                    row.get("resolved")
                    and row.get("execute")
                    and row.get("status") == "EXECUTE"
                    and not row.get("clarification_required")
                    and not row.get("is_fake")
                    and not row.get("skipped_reason")
                )
                if executable:
                    task_id = candidate_task_id
                    if task_id == 0:
                        stop_path = "audio" if source == "acoustic_stop" else "llm"
            except ValueError as error:
                row["mapping_error"] = str(error)

        if task_id is not None and 0 <= task_id < len(TASK_NAMES):
            row["task_id"] = task_id
            row["task_name"] = TASK_NAMES[task_id]
        elif candidate_task_id is not None and 0 <= candidate_task_id < len(TASK_NAMES):
            row["candidate_task_id"] = candidate_task_id
            row["candidate_task_name"] = TASK_NAMES[candidate_task_id]
        if stop_path:
            row["stop_path"] = stop_path
            row["stop_detected"] = True
        row["execution_authorized"] = False
        row["received_monotonic_s"] = time.monotonic()

        with self._lock:
            self._sequence += 1
            row["sequence"] = self._sequence
            self._events.append(row)
            if kind == "models.ready":
                self._info = copy.deepcopy(row.get("info"))
                self._status = "ready"
                self._error = None
            elif kind == "session.started":
                self._status = "listening"
            elif kind == "llm.error" or (isinstance(kind, str) and kind.endswith(".error")):
                self._status = "error"
                self._error = row.get("message", "Speech recognition failed.")

    def _set_error(self, message: str, details: str | None = None):
        with self._lock:
            self._status = "error"
            self._error = message
        self._publish(
            {
                "type": "speech.error",
                "message": message,
                "traceback": details,
            }
        )

    def _run(self):
        try:
            asyncio.run(self._main())
        except Exception as error:
            self._set_error(
                f"{type(error).__name__}: {error}", traceback.format_exc()
            )
        finally:
            with self._lock:
                if self._status not in ("error", "unavailable"):
                    self._status = "closed" if self._closed else "stopped"

    async def _main(self):
        loop = asyncio.get_running_loop()
        stop_event = asyncio.Event()
        with self._lock:
            self._loop = loop
            self._stop_event = stop_event
            if self._closed:
                stop_event.set()
        if stop_event.is_set():
            return
        recognizer = None
        listen_task = None
        try:
            if not self.config_path.is_file():
                raise FileNotFoundError(f"Voice configuration not found: {self.config_path}")
            sdk_source = str(SDK_SOURCE)
            if sdk_source not in sys.path:
                sys.path.insert(0, sdk_source)
            from streamingcommand import StreamingCommand, StreamingConfig

            config = StreamingConfig.load(self.config_path)
            # EGSI expects weights to be staged before startup; never download at runtime.
            config.offline = True
            if self.model_device:
                config.asr.device = self.model_device
                config.command.device = self.model_device
            recognizer = StreamingCommand(config=config)
            await recognizer.start()
            self._publish({"type": "models.ready", "info": recognizer.info()})
            listen_task = asyncio.create_task(self._listen(recognizer))
            stop_task = asyncio.create_task(stop_event.wait())
            done, pending = await asyncio.wait(
                (listen_task, stop_task), return_when=asyncio.FIRST_COMPLETED
            )
            if listen_task in done and not stop_event.is_set():
                error = listen_task.exception()
                if error is not None:
                    raise error
                raise RuntimeError("Microphone stream ended unexpectedly.")
            for task in pending:
                task.cancel()
            await asyncio.gather(*pending, return_exceptions=True)
        except asyncio.CancelledError:
            raise
        except Exception as error:
            self._set_error(f"{type(error).__name__}: {error}", traceback.format_exc())
        finally:
            if listen_task is not None and not listen_task.done():
                listen_task.cancel()
                await asyncio.gather(listen_task, return_exceptions=True)
            if recognizer is not None:
                try:
                    await recognizer.close()
                except Exception as error:
                    self._set_error(
                        f"Could not close speech models: {error}",
                        traceback.format_exc(),
                    )

    async def _listen(self, recognizer):
        async for event in recognizer.listen(device=self.device):
            self._publish(event)

    def close(self, timeout: float = 30.0):
        with self._lock:
            if self._closed:
                thread = self._thread
            else:
                self._closed = True
                thread = self._thread
                loop, stop_event = self._loop, self._stop_event
                if loop is not None and stop_event is not None and not loop.is_closed():
                    loop.call_soon_threadsafe(stop_event.set)
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=timeout)
            if thread.is_alive():
                raise RuntimeError("Speech worker did not stop within 30 seconds.")
