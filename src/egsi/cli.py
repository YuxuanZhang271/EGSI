"""Command-line entry points for local shadow-mode operation."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

from .api import serve
from .crf import iter_crf_events, load_crf_state
from .service import EGSIService


def _root(value: str | None) -> Path:
    return Path(value).resolve() if value else Path.cwd().resolve()


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(prog="egsi")
    parser.add_argument("--root", help="project root (defaults to current directory)")
    commands = parser.add_subparsers(dest="command", required=True)

    serve_parser = commands.add_parser("serve", help="run the loopback-only API")
    serve_parser.add_argument("--host", default="127.0.0.1")
    serve_parser.add_argument("--port", type=int, default=8090)

    crf_parser = commands.add_parser("import-crf", help="import a CRF recording snapshot")
    crf_parser.add_argument("recording", type=Path)
    crf_parser.add_argument("--case-id")
    crf_parser.add_argument("--at", type=float, help="recording elapsed time in seconds")

    index_parser = commands.add_parser("index", help="build optional local Qdrant index")
    index_parser.add_argument(
        "--document-type",
        choices=("guideline", "experience", "dataset_observation", "both", "all"),
        default="guideline",
    )
    index_parser.add_argument("--qdrant", type=Path)

    decision_parser = commands.add_parser("decide", help="produce a shadow-mode suggestion")
    decision_parser.add_argument("--use-vlm", action="store_true")
    decision_parser.add_argument("--image", type=Path)

    events_parser = commands.add_parser("events", help="show locally stored event history")
    events_parser.add_argument("--limit", type=int, default=50)

    args = parser.parse_args(argv)
    root = _root(args.root)
    service = EGSIService(root=root, qdrant_path=getattr(args, "qdrant", None))

    if args.command == "serve":
        serve(service, host=args.host, port=args.port)
    elif args.command == "import-crf":
        state = load_crf_state(
            args.recording,
            case_id=args.case_id,
            as_of_elapsed_s=args.at,
        )
        service.update_state(state)
        imported = 0
        for event in iter_crf_events(args.recording, as_of_elapsed_s=args.at):
            if args.at is not None and float(event.get("elapsed_s", 0)) > args.at:
                continue
            source_file = Path(event.get("_source_file", "recording"))
            identity = f"{source_file.name}:{event.get('_line_number', '')}:{event.get('sequence', '')}"
            try:
                event_time = datetime.fromisoformat(
                    str(event.get("timestamp", "")).replace("Z", "+00:00")
                )
                if event_time.tzinfo is None:
                    event_time = state.updated_at
            except ValueError:
                event_time = state.updated_at
            service.store.append(
                str(event["type"]),
                event["data"],
                source="CRF recording",
                timestamp=event_time.astimezone(timezone.utc),
                event_id=f"crf:{args.case_id or source_file.parent.parent.name}:{identity}",
            )
            imported += 1
        print(
            json.dumps(
                {
                    "events_imported": imported,
                    "case_id": state.case_id,
                    "state_updated_at": state.updated_at.isoformat(),
                    "phase": state.phase.value if state.phase else None,
                    "anatomy_observations": len(state.anatomy),
                    "instrument_observations": len(state.instruments),
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    elif args.command == "index":
        kinds = (
            ("guideline", "experience")
            if args.document_type == "both"
            else (
                ("guideline", "experience", "dataset_observation")
                if args.document_type == "all"
                else (args.document_type,)
            )
        )
        for kind in kinds:
            count = service.retriever.index_dense(kind)
            print(f"{kind}: indexed {count} records")
    elif args.command == "decide":
        print(
            json.dumps(
                service.decide(
                    image_path=args.image,
                    use_vlm=args.use_vlm,
                ),
                indent=2,
                ensure_ascii=False,
            )
        )
    elif args.command == "events":
        print(
            json.dumps(
                service.store.list_events(limit=args.limit),
                indent=2,
                ensure_ascii=False,
            )
        )


if __name__ == "__main__":
    main()
