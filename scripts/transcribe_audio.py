#!/usr/bin/env python3
"""Use EGSI's vendored StreamingASR on a short local audio clip."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SDK_SOURCE = ROOT / "vendor" / "streamingcommand_sdk" / "src"
DEFAULT_CONFIG = ROOT / "config" / "voice.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--prompt", default="")
    args = parser.parse_args()

    sys.path.insert(0, str(SDK_SOURCE))

    async def transcribe() -> dict:
        from streamingcommand import StreamingASR, StreamingConfig

        config = StreamingConfig.load(args.config)
        config.offline = True
        config.parallel_start = False
        config.command.enabled = False
        config.command.acoustic_stop = False
        if os.environ.get("VOICE_DEVICE"):
            config.asr.device = os.environ["VOICE_DEVICE"]
        config.asr.num_workers = 1
        config.asr.warmup = False
        config.recording.enabled = False
        config.recording.events = False
        recognizer = await StreamingASR.initialize(config=config)
        if args.prompt and recognizer.asr is not None:
            recognizer.asr.context = "\n".join(
                item for item in (recognizer.asr.context, args.prompt) if item
            )
        events = []
        try:
            async for event in recognizer.transcribe_file(args.audio, realtime=False):
                if str(event.get("type", "")).startswith(
                    ("transcript.", "transcription.")
                ):
                    events.append(
                        {
                            key: event[key]
                            for key in (
                                "type",
                                "text",
                                "segment_id",
                                "start_ms",
                                "end_ms",
                                "is_final",
                                "confidence",
                            )
                            if key in event
                        }
                    )
        finally:
            await recognizer.close()
        finals = [
            str(event.get("text", "")).strip()
            for event in events
            if event.get("is_final") is True
            or str(event.get("type", "")).endswith((".final", ".completed"))
        ]
        partials = [
            str(event.get("text", "")).strip()
            for event in events
            if str(event.get("type", "")).endswith(".partial")
        ]
        return {
            "transcript": " ".join(text for text in finals if text)
            or (partials[-1] if partials else ""),
            "is_final": bool(finals),
            "segments": events,
            "source": "EGSI vendored StreamingASR offline profile",
        }

    try:
        result = asyncio.run(transcribe())
    except Exception as error:
        result = {"error": f"{type(error).__name__}: {error}"}
        print("EGSI_ASR_JSON=" + json.dumps(result, ensure_ascii=False))
        return 2
    print("EGSI_ASR_JSON=" + json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
