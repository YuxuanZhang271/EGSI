#!/usr/bin/env python3
"""Use CRF's offline ASR-only pipeline on a short, extracted local audio clip."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--crf-root", type=Path, required=True)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--prompt", default="")
    args = parser.parse_args()

    crf_root = args.crf_root.expanduser().resolve()
    sdk_source = crf_root / "src" / "llm" / "streamingcommand_sdk" / "src"
    sys.path.insert(0, str(sdk_source))
    config_path = args.config or crf_root / "src" / "llm" / "settings.json"

    async def transcribe() -> dict:
        from streamingcommand import StreamingASR, StreamingConfig

        config = StreamingConfig.load(config_path)
        config.offline = True
        config.parallel_start = False
        config.command.enabled = False
        config.command.acoustic_stop = False
        config.asr.device = "cuda:0" if os.environ.get("CUDA_VISIBLE_DEVICES") else "auto"
        config.asr.num_workers = 1
        config.asr.warmup = False
        # This replay demo returns text to the UI; do not create an additional
        # persistent CRF audio/event archive.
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
            "source": "CRF StreamingASR offline profile",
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
