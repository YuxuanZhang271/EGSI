#!/usr/bin/env python3
"""Start the local VLM service and the read-only EGSI replay UI."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_VIDEO_ROOT = Path("/home/yuxuanzhang/Workspace/Datasets/002_S8a_videos")
DEFAULT_ANNOTATIONS = Path("/home/yuxuanzhang/Workspace/Datasets/Gastro28")
DEFAULT_CRF_ROOT = ROOT.parent / "CRF"


def _conda_base() -> Path:
    conda = shutil.which("conda")
    if not conda:
        raise RuntimeError("Conda was not found on PATH.")
    result = subprocess.run(
        [conda, "info", "--base"],
        check=True,
        capture_output=True,
        text=True,
        timeout=15,
    )
    return Path(result.stdout.strip()).expanduser().resolve()


def _env_python(base: Path, name: str) -> Path:
    path = base / "envs" / name / "bin" / "python"
    if not path.is_file():
        raise RuntimeError(f"Conda environment '{name}' Python not found at {path}")
    return path


def _stop_process(process: subprocess.Popen | None) -> None:
    if process is None or process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        process.wait(timeout=15)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait(timeout=5)


def _wait_for_vlm(
    base_url: str,
    model_name: str,
    process: subprocess.Popen | None,
    timeout_s: float,
) -> None:
    deadline = time.monotonic() + timeout_s
    last_error = "the model endpoint has not responded yet"
    request = Request(
        base_url.rstrip("/") + "/models",
        headers={"Authorization": "Bearer local"},
    )
    while True:
        if process is not None and process.poll() is not None:
            raise RuntimeError(
                f"Local VLM server exited before becoming ready "
                f"(exit code {process.returncode})."
            )
        try:
            with urlopen(request, timeout=min(3.0, timeout_s)) as response:
                payload = json.loads(response.read().decode("utf-8"))
            model_ids = {
                item.get("id")
                for item in payload.get("data", [])
                if isinstance(item, dict) and isinstance(item.get("id"), str)
            }
            if model_name in model_ids:
                return
            last_error = (
                f"endpoint responded but model {model_name!r} was not listed "
                f"(served models: {sorted(model_ids)})"
            )
        except Exception as error:
            last_error = str(error)

        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        time.sleep(min(2.0, remaining))
    raise RuntimeError(
        f"Timed out waiting {timeout_s:g}s for local VLM model "
        f"{model_name!r} at {base_url}: {last_error}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--video-root",
        type=Path,
        default=Path(os.environ.get("VIDEO_ROOT", DEFAULT_VIDEO_ROOT)),
    )
    parser.add_argument(
        "--annotations",
        type=Path,
        default=Path(os.environ.get("GASTRO28_ROOT", DEFAULT_ANNOTATIONS)),
    )
    parser.add_argument(
        "--crf-root",
        type=Path,
        default=Path(os.environ.get("CRF_ROOT", DEFAULT_CRF_ROOT)),
    )
    parser.add_argument("--model-id", default=os.environ.get("VLM_MODEL_ID", "Qwen/Qwen3.5-4B"))
    parser.add_argument("--model-name", default=os.environ.get("VLM_MODEL", "Qwen3.5-4B"))
    parser.add_argument("--vlm-port", type=int, default=int(os.environ.get("VLM_PORT", "8000")))
    parser.add_argument("--web-port", type=int, default=int(os.environ.get("WEB_PORT", "8091")))
    parser.add_argument(
        "--vlm-startup-timeout",
        type=float,
        default=float(os.environ.get("VLM_STARTUP_TIMEOUT", "600")),
        help="seconds to wait for the local VLM model before starting the UI",
    )
    parser.add_argument("--vlm-gpu", default=os.environ.get("VLM_GPU", "1"))
    parser.add_argument("--scope-gpu", default=os.environ.get("SCOPE_GPU", "0"))
    parser.add_argument("--no-vlm-server", action="store_true", help="use an already-running loopback VLM")
    args = parser.parse_args(argv)
    if args.vlm_startup_timeout <= 0:
        parser.error("--vlm-startup-timeout must be positive")

    video_root = args.video_root.expanduser().resolve()
    annotation_root = args.annotations.expanduser().resolve()
    crf_root = args.crf_root.expanduser().resolve()
    if not video_root.is_dir():
        raise FileNotFoundError(f"Video root does not exist: {video_root}")
    if not crf_root.is_dir():
        raise FileNotFoundError(f"CRF repository does not exist: {crf_root}")

    base = _conda_base()
    vlm_python = _env_python(base, "vlm")
    scope_python = _env_python(base, "scope")
    asr_override = os.environ.get("ASR_PYTHON")
    asr_python = (
        Path(asr_override).expanduser().resolve()
        if asr_override
        else _env_python(base, "crf")
    )
    vlm_base_url = f"http://127.0.0.1:{args.vlm_port}/v1"
    vlm_process = None

    if not args.no_vlm_server:
        vlm_env = os.environ.copy()
        vlm_env.pop("PYTHONPATH", None)
        vlm_env["CUDA_VISIBLE_DEVICES"] = str(args.vlm_gpu)
        vllm_executable = vlm_python.parent / "vllm"
        if not vllm_executable.is_file():
            raise RuntimeError(f"vLLM executable not found: {vllm_executable}")
        vlm_command = [
            str(vllm_executable),
            "serve",
            args.model_id,
            "--host",
            "127.0.0.1",
            "--port",
            str(args.vlm_port),
            "--served-model-name",
            args.model_name,
            "--tensor-parallel-size",
            "1",
            "--max-model-len",
            "8192",
            "--max-num-seqs",
            "2",
            "--limit-mm-per-prompt",
            '{"image":4}',
            "--gpu-memory-utilization",
            "0.68",
            "--disable-log-requests",
        ]
        vlm_process = subprocess.Popen(
            vlm_command,
            env=vlm_env,
            start_new_session=True,
        )
        print(
            f"Started local VLM server (PID {vlm_process.pid}) on "
            f"http://127.0.0.1:{args.vlm_port}/v1 using {args.model_id}",
            flush=True,
        )

    web_env = os.environ.copy()
    web_env.update(
        {
            "CUDA_VISIBLE_DEVICES": str(args.scope_gpu),
            "CRF_ROOT": str(crf_root),
            "ASR_PYTHON": str(asr_python),
            "VLM_BASE_URL": vlm_base_url,
            "VLM_MODEL": args.model_name,
            "GASTRO28_ROOT": str(annotation_root),
            "PYTHONPATH": os.pathsep.join(
                [
                    str(ROOT / "src"),
                    str(crf_root / "src"),
                    os.environ.get("PYTHONPATH", ""),
                ]
            ).rstrip(os.pathsep),
        }
    )
    web_command = [
        str(scope_python),
        "-m",
        "egsi.demo_web",
        "--host",
        "127.0.0.1",
        "--port",
        str(args.web_port),
        "--video-root",
        str(video_root),
        "--annotations",
        str(annotation_root),
        "--crf-root",
        str(crf_root),
        "--knowledge-root",
        str(ROOT / "knowledge"),
    ]
    web_process = None
    try:
        print(
            f"Waiting for local VLM model {args.model_name!r} at {vlm_base_url} "
            f"(up to {args.vlm_startup_timeout:g}s)...",
            flush=True,
        )
        _wait_for_vlm(
            vlm_base_url,
            args.model_name,
            vlm_process,
            args.vlm_startup_timeout,
        )
        print("Local VLM is ready.", flush=True)
        web_process = subprocess.Popen(web_command, env=web_env)
        print(
            f"Open http://127.0.0.1:{args.web_port} · local video replay only · "
            "no robot-control endpoint",
            flush=True,
        )
        return web_process.wait()
    except KeyboardInterrupt:
        return 0
    finally:
        if web_process is not None and web_process.poll() is None:
            web_process.terminate()
            try:
                web_process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                web_process.kill()
                web_process.wait(timeout=5)
        _stop_process(vlm_process)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(2)
