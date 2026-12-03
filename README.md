# EGSI local surgical video replay

This repository contains a loopback-only, read-only replay demo for local
Gastro28 case videos. It combines CRF's offline SCOPE segmentation and temporal
phase models, a local Qwen3.5-4B VLM, and optional CRF StreamingASR.

The UI presents image-space endoscope framing candidates, allow-listed
instrument suggestions, phase context, and ASR/LLM feedback. All model outputs
are unreviewed suggestions for human review. The demo has no robot-control
endpoint and does not connect to hardware.

## Run

From the repository root:

```bash
bash scripts/run_surgical_demo.sh
```

Open [http://127.0.0.1:8091](http://127.0.0.1:8091). The launcher uses the
existing `vlm`, `scope`, and `crf` Conda environments, CRF source/checkpoints,
and local video/annotation directories. Defaults are:

- Videos: `/home/yuxuanzhang/Workspace/Datasets/002_S8a_videos`
- Annotations: `/home/yuxuanzhang/Workspace/Datasets/Gastro28`
- CRF source: `../CRF`
- VLM: `Qwen/Qwen3.5-4B`

The first model load can take a few minutes and may download weights into the
Hugging Face cache. The launcher waits for the local VLM to be ready before
printing the UI URL; the default timeout is 600 seconds. Override it with
`--vlm-startup-timeout` or `VLM_STARTUP_TIMEOUT`.

Useful environment overrides:

| Variable | Purpose |
|---|---|
| `CRF_ROOT` | CRF source and model directory |
| `VIDEO_ROOT` | Local video directory |
| `GASTRO28_ROOT` | Local annotation directory |
| `VLM_MODEL_ID`, `VLM_MODEL` | Model ID and served alias |
| `VLM_GPU`, `SCOPE_GPU` | GPU assignments |
| `VLM_PORT`, `WEB_PORT` | Loopback service ports |
| `ASR_PYTHON` | CRF Conda Python for offline transcription |

Use `python3 scripts/run_surgical_demo.py --no-vlm-server` only when a
compatible VLM is already running on the configured loopback port. Full case
videos can be selected for ASR; the supplied `extract/` clips have no audio.
ASR can return an empty transcript, and speech recognition quality on
speech-containing footage has not been validated.

## Evidence and safety boundaries

- SCOPE segmentation and temporal phase predictions are model outputs, not
  reviewed clinical findings.
- Gastro28 phase summaries are sparse dataset observations, not guidelines,
  procedure order, or evidence of task completion.
- Endoscope candidates are image coordinates, not physical robot targets.
- Instrument suggestions require human review and do not authorize delivery.
- Video, ASR, and VLM processing stays local; the web and VLM servers bind to
  loopback. The demo does not issue robot commands.

## Tests

```bash
conda run -n vlm python -m pytest -q
bash -n scripts/run_surgical_demo.sh
```

## Project contents

```text
scripts/                         # Local VLM/UI launcher and CRF ASR adapter
src/egsi/demo_web.py             # Replay server and read-only CRF adapter
src/egsi/static/surgical_demo.html
knowledge/dataset_observations/  # Phase summaries shown as dataset context
tests/test_demo.py
```
