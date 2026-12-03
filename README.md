# EGSI — Experience-Grounded Surgical Intelligence

EGSI is a **shadow-mode research prototype** for state-aware surgical workflow assistance. It provides provenance-aware surgical state, CRF recording import, a local SQLite event store, a YAML workflow taxonomy, evidence-separated retrieval, decision validation, a loopback JSON API, and optional frame-only VLM observations.

> **Safety and scope:** EGSI does not connect to or command a robot. Its workflow taxonomy is not a clinical protocol, and the repository contains no source-reviewed gastrectomy guideline. Recommendations are research outputs for human review, not clinical advice or authorization to act.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m pip install -e ".[dev]"
python -m egsi.cli --root . serve --port 8090
```

The API binds to `127.0.0.1`:

```bash
curl http://127.0.0.1:8090/health
curl http://127.0.0.1:8090/api/workflow
curl -X POST http://127.0.0.1:8090/api/decision \
  -H 'Content-Type: application/json' -d '{}'
```

Available routes include `GET /api/state`, `GET /api/events`, `GET /api/workflow`, `POST /api/state`, `POST /api/decision`, `POST /api/retrieve`, and `POST /api/validate`. `POST /api/observe-frame` is an optional VLM path: findings are recorded as unreviewed observations and do not automatically update state. A decision is logged locally; validation cannot authorize execution.

The default retriever is local lexical BM25. Optional dense retrieval and VLM support can be installed with:

```bash
python -m pip install -e ".[rag,vlm]"
```

The optional VLM is only called when explicitly requested. It defaults to `http://127.0.0.1:8000/v1`; remote hosts are denied unless `EGSI_ALLOW_REMOTE_VLM=1` is set. Keep surgical data local.

## Data and reports

### Import a CRF recording

CRF recordings use segmented `events.jsonl` files. Import a snapshot without connecting to hardware:

```bash
python -m egsi.cli --root . import-crf "../CRF/recordings/SESSION_ID" \
  --case-id S01 --at 120
```

### Gastro28 annotation inventory

The [Gastro28 annotation summary](reports/gastro28/annotation-summary.md) is a descriptive inventory of sparse context annotations. It does not establish a complete procedure chronology, clinical guidance, task completion, or an optimal action. The optional JSON manifest contains frame-path references, not copied image data.

Generate or refresh the report from a local dataset copy:

```bash
python scripts/summarize_gastro28.py "/path/to/Gastro28" \
  --output reports/gastro28/annotation-summary.md \
  --json-output reports/gastro28/manifest.json
```

The summary is a project report; the generated manifest is local/ignored data. Neither contains copied frames. Do not commit sensitive dataset paths or clinical data without review.

## Knowledge and evaluation

- Add guideline records under `knowledge/guidelines/` only with traceable sources and appropriate expert review. The live guideline retriever excludes unreviewed content.
- Keep case demonstrations separate under `knowledge/experience/`; observed behavior is not authoritative guidance. Experience retrieval must be explicitly requested.
- Gastro28 clip annotations and aggregate summaries are grouped separately under `knowledge/dataset_observations/` and can only be retrieved explicitly as `dataset_observation`; they are not procedural guidance. Rebuild them with `python scripts/build_gastro28_knowledge.py "/path/to/Gastro28"`. Detailed per-clip records are local/git-ignored pending source licensing confirmation.
- `POST /api/retrieve` accepts an optional `stage_id` for stage-filtered retrieval (for example, `phase_02`); dataset observations remain opt-in via `document_type: "dataset_observation"`.
- Public source candidates and their validation status are listed in [`knowledge/public_references.md`](knowledge/public_references.md); no public procedural recommendations have been imported yet.
- `knowledge/workflow_graph.yaml` is **taxonomy only**: it has no validated transitions, prerequisites, completion criteria, or robot actions.
- Benchmark queries are JSONL records with `query`, `relevant_ids`, and optional `document_type`, `procedure`, and `stage_id`. Evaluate with `python scripts/evaluate_retrieval.py queries.jsonl`.
- Run tests with `python -m pytest` after installing the `dev` extra.

## Project map

```text
.
├── README.md
├── PLAN.md                         # Research roadmap and design note
├── data/                           # Local SQLite state/event store (ignored)
├── docs/                           # Architecture notes and diagrams
├── figures/                        # Proposed research illustrations
├── knowledge/                      # Workflow, capability, guideline, experience data
├── reports/gastro28/               # Final annotation report and local manifest
├── scripts/                        # Report and retrieval-evaluation commands
├── src/egsi/                       # Python package and API
└── tests/                           # Automated tests
```

The [implemented MVP overview](docs/egsi-system-overview.jpg) describes current repository behavior. The [research architecture note](docs/system_architecture.md), [workflow illustration](figures/workflow.png), and `PLAN.md` describe proposed work and must not be read as implemented or clinically validated capabilities.
