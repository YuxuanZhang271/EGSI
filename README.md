# EGSI real-time surgical video replay

EGSI is a loopback-only, read-only research demo for local Gastro28 MP4 files.
During browser playback it continuously feeds the current video time to SCOPE
segmentation and temporal phase workers. A separate persistent microphone
session runs StreamingASR and CRF's command/slot LLM. The existing local
Qwen3.5-4B VLM remains available through **Analyze progress**.

The speech parser displays recognized task names and slots for review; it does
not dispatch tasks. There are no robot-control endpoints or hardware
connections. All visual, speech, and phase outputs are unreviewed model
suggestions.

## Setup

The runtime uses the existing `scope` and `vlm` Conda environments. Use a
Python 3.12 `scope` environment with PyTorch, OpenCV, Ultralytics, and PortAudio.
Install the EGSI SCOPE extra and the vendored StreamingCommand package from the
repository root:

```bash
conda activate scope
conda install -c conda-forge portaudio
python -m pip install -e ".[scope,dev]"
python -m pip install -e "./vendor/streamingcommand_sdk[zipformer-stop]"
```

Install a PyTorch wheel appropriate for the host’s CPU/CUDA setup before the
pip commands if the environment does not already have a compatible wheel.
Keep the existing `vlm` environment for the local vLLM server.

Prepare the SCOPE checkpoints and pinned speech/command models:

```bash
python scripts/prepare_models.py --scope-source /path/to/scope/checkpoints
```

`--scope-source` is only used to copy and verify checkpoints once; CRF is not
needed at runtime. It can point to any directory with the checkpoint filenames
listed in `src/egsi/scope/models.json` (for example, `../CRF/models/scope` if
that folder is present). This checkout does not currently contain those weight
files. The segmentation model must match the
paired Causal MS-TCN or TeCNO temporal checkpoint. Speech weights are
downloaded into `models/llm/` and require about 12 GB. Model weights and
recognition archives are excluded from Git.

To prepare just the speech models after SCOPE weights are already installed:

```bash
python scripts/prepare_models.py --skip-scope
```

## Run

From the repository root:

```bash
bash scripts/run_surgical_demo.sh
```

Open [http://127.0.0.1:8091](http://127.0.0.1:8091). The launcher starts the
local VLM server, the EGSI replay server, and the live microphone worker. The
default local inputs are:

- Videos: `/home/yuxuanzhang/Workspace/Datasets/002_S8a_videos`
- Annotations: `/home/yuxuanzhang/Workspace/Datasets/Gastro28`
- SCOPE checkpoints: `models/scope/`
- Voice configuration/cache: `config/voice.json`, `models/llm/`
- VLM: `Qwen/Qwen3.5-4B`

The VLM server must finish loading before the launcher prints the UI URL. Its
startup timeout defaults to 600 seconds; override it with
`--vlm-startup-timeout` or `VLM_STARTUP_TIMEOUT`. Use
`--no-vlm-server` only when a compatible VLM is already running on the
configured loopback port. Use `--no-voice` to run without microphone inference.

Useful options and environment overrides:

| Option / variable | Purpose |
|---|---|
| `--video-root`, `VIDEO_ROOT` | Local MP4 directory |
| `--annotations`, `GASTRO28_ROOT` | Local Gastro28 annotation directory |
| `--scope-model`, `--temporal-model` | Select the paired SCOPE checkpoints |
| `--voice-config` | Select the StreamingCommand configuration |
| `--microphone`, `MICROPHONE` | Select a host microphone; default is system input |
| `VLM_MODEL_ID`, `VLM_MODEL` | VLM model ID and served alias |
| `VLM_GPU`, `SCOPE_GPU`, `VOICE_GPU` | Assign VLM, SCOPE, and optional separate voice GPUs |
| `VOICE_DEVICE` | Torch device for the voice models, such as `cuda:1` or `cpu` |
| `VLM_PORT`, `WEB_PORT` | Loopback service ports |
| `ASR_PYTHON` | Optional interpreter for offline video-audio transcription |

Set `asr.device` and `command.device` in `config/voice.json` to control their
device selection when `VOICE_DEVICE` is unset. `VOICE_GPU` adds that GPU to the
web process's visible devices and defaults voice inference to it, keeping SCOPE
on `SCOPE_GPU`. The speech SDK runs continuously after model startup and
archives its audio and events under `logs/voice/archives/`; disable this in the
voice config if local microphone archiving is not wanted.

## Runtime and evidence boundaries

- MP4 decode, SCOPE segmentation/flow, temporal phase, live ASR/task parsing,
  and web requests run independently. The playback and inference queues are
  bounded and coalesce stale frame requests.
- Temporal phase samples follow video time at approximately 1 Hz. Seeking or
  discontinuous playback resets its causal context.
- ASR transcripts and task/slot results are display-only. Audio, transcript,
  and LLM Stop detections produce visible events but never trigger actions.
- SCOPE masks and temporal phase labels are model outputs, not reviewed
  clinical findings. Gastro28 summaries are dataset observations, not
  guidelines or recommended procedure order.
- Endoscope candidates are image coordinates, not robot targets. Instrument
  suggestions do not authorize delivery.
- Video, microphone, and VLM processing stays local. Both web and VLM servers
  bind to loopback; the app exposes no robot-control endpoint.

## Tests

```bash
conda run -n vlm python -m pytest -q
bash -n scripts/run_surgical_demo.sh
```

## Project contents

```text
config/voice.json                  # EGSI-owned streaming ASR/command config
scripts/prepare_models.py          # Checkpoint staging and voice-model download
scripts/run_surgical_demo.py       # Local VLM and replay launcher
scripts/transcribe_audio.py        # Offline video-audio ASR helper
src/egsi/demo_web.py               # Replay web server and VLM adapter
src/egsi/realtime.py               # Independent decode/segmentation/phase workers
src/egsi/speech.py                 # Passive live ASR/task event adapter
src/egsi/scope/                    # Vendored SCOPE model and camera modules
vendor/streamingcommand_sdk/       # Vendored SDK, licenses, and provenance
knowledge/dataset_observations/    # Dataset context shown in the UI
tests/                             # Hardware-free regression tests
```
