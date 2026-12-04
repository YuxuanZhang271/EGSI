#!/usr/bin/env python3
"""Start the local VLM service and EGSI's read-only MP4/audio inference UI."""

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
DEFAULT_SCOPE_MODEL = ROOT / "models" / "scope" / "gastro28_yolo26m_seg.pt"
DEFAULT_TEMPORAL_MODEL = ROOT / "models" / "scope" / "YOLO26m_CausalMSTCN_fold0.pt"
DEFAULT_VOICE_CONFIG = ROOT / "config" / "voice.json"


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
    parser.add_argument("--scope-model", type=Path, default=DEFAULT_SCOPE_MODEL)
    parser.add_argument("--temporal-model", type=Path, default=DEFAULT_TEMPORAL_MODEL)
    parser.add_argument("--voice-config", type=Path, default=DEFAULT_VOICE_CONFIG)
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
    parser.add_argument("--voice-gpu", default=os.environ.get("VOICE_GPU"))
    parser.add_argument("--voice-device", default=os.environ.get("VOICE_DEVICE"))
    parser.add_argument("--microphone", default=os.environ.get("MICROPHONE"))
    parser.add_argument("--asr-python", default=os.environ.get("ASR_PYTHON"))
    parser.add_argument("--no-voice", action="store_true", help="disable live microphone ASR")
    parser.add_argument("--no-vlm-server", action="store_true", help="use an already-running loopback VLM")
    args = parser.parse_args(argv)
    if args.vlm_startup_timeout <= 0:
        parser.error("--vlm-startup-timeout must be positive")

    video_root = args.video_root.expanduser().resolve()
    annotation_root = args.annotations.expanduser().resolve()
    scope_model = args.scope_model.expanduser().resolve()
    temporal_model = args.temporal_model.expanduser().resolve()
    voice_config = args.voice_config.expanduser().resolve()
    if not video_root.is_dir():
        raise FileNotFoundError(f"Video root does not exist: {video_root}")
    if not scope_model.is_file():
        raise FileNotFoundError(
            f"SCOPE segmentation checkpoint missing: {scope_model}. "
            "Run scripts/prepare_models.py first."
        )
    if not temporal_model.is_file():
        raise FileNotFoundError(
            f"SCOPE temporal checkpoint missing: {temporal_model}. "
            "Run scripts/prepare_models.py first."
        )
    if not voice_config.is_file():
        raise FileNotFoundError(f"Voice configuration missing: {voice_config}")

    base = _conda_base()
    vlm_python = _env_python(base, "vlm")
    scope_python = _env_python(base, "scope")
    asr_python = (
        Path(args.asr_python).expanduser().resolve()
        if args.asr_python
        else scope_python
    )
    vlm_base_url = f"http://127.0.0.1:{args.vlm_port}/v1"
    visible_gpus = [str(args.scope_gpu)]
    voice_device = args.voice_device
    if args.voice_gpu is not None:
        if str(args.voice_gpu) not in visible_gpus:
            visible_gpus.append(str(args.voice_gpu))
        if voice_device is None:
            voice_device = (
                "cuda:0"
                if str(args.voice_gpu) == str(args.scope_gpu)
                else f"cuda:{visible_gpus.index(str(args.voice_gpu))}"
            )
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
            "CUDA_VISIBLE_DEVICES": ",".join(visible_gpus),
            "ASR_PYTHON": str(asr_python),
            "VLM_BASE_URL": vlm_base_url,
            "VLM_MODEL": args.model_name,
            "GASTRO28_ROOT": str(annotation_root),
            "PYTHONPATH": os.pathsep.join(
                [
                    str(ROOT / "src"),
                    str(ROOT / "vendor" / "streamingcommand_sdk" / "src"),
                    os.environ.get("PYTHONPATH", ""),
                ]
            ).rstrip(os.pathsep),
        }
    )
    if voice_device:
        web_env["VOICE_DEVICE"] = voice_device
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
        "--knowledge-root",
        str(ROOT / "knowledge"),
        "--scope-model",
        str(scope_model),
        "--temporal-model",
        str(temporal_model),
        "--voice-config",
        str(voice_config),
        "--asr-python",
        str(asr_python),
    ]
    if args.microphone:
        web_command.extend(["--microphone", args.microphone])
    if voice_device:
        web_command.extend(["--voice-device", voice_device])
    if args.no_voice:
        web_command.append("--no-voice")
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
            "live microphone inference · no robot-control endpoint",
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
