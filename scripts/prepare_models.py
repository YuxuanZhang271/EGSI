#!/usr/bin/env python3
"""Verify/copy SCOPE checkpoints and prepare pinned StreamingCommand weights."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SCOPE_MODELS = ROOT / "models" / "scope"
SCOPE_MANIFEST = ROOT / "src" / "egsi" / "scope" / "models.json"
VOICE_CONFIG = ROOT / "config" / "voice.json"
SDK_SOURCE = ROOT / "vendor" / "streamingcommand_sdk" / "src"
REQUIRED_SCOPE = "gastro28_yolo26m_seg.pt"
TEMPORAL_SCOPE = ("YOLO26m_CausalMSTCN_fold0.pt", "YOLO26m_TeCNO_fold0.pt")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify(path: Path, entry: dict) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"Model file is missing: {path}")
    if path.stat().st_size != entry["bytes"] or sha256(path) != entry["sha256"]:
        raise ValueError(f"Model does not match the tracked SCOPE manifest: {path}")


def prepare_scope(source_root: Path | None) -> None:
    manifest = json.loads(SCOPE_MANIFEST.read_text(encoding="utf-8"))
    expected = {item["name"]: item for item in manifest["files"]}
    SCOPE_MODELS.mkdir(parents=True, exist_ok=True)

    for name in (REQUIRED_SCOPE, *TEMPORAL_SCOPE):
        destination = SCOPE_MODELS / name
        if destination.exists():
            verify(destination, expected[name])
            continue
        source = source_root / name if source_root else None
        if source is None or not source.is_file():
            continue
        verify(source, expected[name])
        with tempfile.NamedTemporaryFile(
            dir=SCOPE_MODELS, prefix=f".{name}.", suffix=".tmp", delete=False
        ) as stream:
            temporary = Path(stream.name)
        try:
            shutil.copyfile(source, temporary)
            verify(temporary, expected[name])
            os.replace(temporary, destination)
        finally:
            temporary.unlink(missing_ok=True)
        print(f"Prepared {destination.relative_to(ROOT)}", flush=True)

    verify(SCOPE_MODELS / REQUIRED_SCOPE, expected[REQUIRED_SCOPE])
    if not any((SCOPE_MODELS / name).is_file() for name in TEMPORAL_SCOPE):
        raise FileNotFoundError(
            f"Install one temporal checkpoint in {SCOPE_MODELS}: "
            + ", ".join(TEMPORAL_SCOPE)
        )
    for name in TEMPORAL_SCOPE:
        path = SCOPE_MODELS / name
        if path.is_file():
            verify(path, expected[name])


def prepare_voice() -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        part
        for part in (str(SDK_SOURCE), env.get("PYTHONPATH", ""))
        if part
    )
    command = [
        sys.executable,
        "-m",
        "streamingcommand.cli",
        "--config",
        str(VOICE_CONFIG),
    ]
    for operation in ("doctor", "download"):
        subprocess.run([*command, operation], cwd=ROOT, env=env, check=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scope-source",
        type=Path,
        help="Directory containing the three paired SCOPE checkpoint filenames.",
    )
    parser.add_argument("--skip-scope", action="store_true")
    parser.add_argument("--skip-voice", action="store_true")
    args = parser.parse_args(argv)
    if args.skip_scope and args.skip_voice:
        parser.error("At least one of SCOPE preparation or voice download is required.")
    if not args.skip_scope:
        prepare_scope(args.scope_source.expanduser().resolve() if args.scope_source else None)
    if not args.skip_voice:
        prepare_voice()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(2)
