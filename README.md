# Building a Surgical RAG System for Qwen3-VL-8B-Instruct

## Implementation in this repository

This repository now contains a runnable **shadow-mode EGSI MVP**: a provenance-aware surgical state contract, CRF JSONL reader, SQLite timeline, YAML workflow taxonomy, evidence-separated retrieval, structured decision service, deterministic validator, loopback JSON API, and a Gastro28 sparse-annotation report generator.

The system intentionally has **no robot execution endpoint**. The checked-in workflow is only a taxonomy copied from Gastro28/CRF phase labels: there is no source-reviewed clinical guideline, no clinical prerequisites/completion checks, and no candidate robot tasks. Consequently, the supervisor abstains instead of inventing a next step. CRF Tasks 0–16 are not exposed as gastrectomy workflow actions.

### Run in the `vlm` Conda environment

```bash
conda activate vlm
python -m pip install -e .

# Optional: local Qdrant + Qwen embedding model, OpenAI-compatible VLM client,
# and pytest. The first dense-index/model use may download model weights.
python -m pip install -e ".[rag,vlm,dev]"

python -m egsi.cli --root . serve --port 8090
```

The service binds to `127.0.0.1` only:

```bash
curl http://127.0.0.1:8090/health
curl http://127.0.0.1:8090/api/workflow
curl -X POST http://127.0.0.1:8090/api/decision \
  -H 'Content-Type: application/json' -d '{}'
```

Useful routes are `GET /api/state`, `GET /api/events`, `GET /api/workflow`,
`POST /api/state`, `POST /api/decision`, `POST /api/retrieve`, and
`POST /api/validate`; `POST /api/observe-frame` is the optional VLM frame-only
path. A frame observation is logged as unreviewed model inference and does not
automatically modify Unified Surgical State. A decision is logged to the local
SQLite store; validation can never authorize execution. The optional VLM defaults to
`http://127.0.0.1:8000/v1` and is only called when explicitly requested with
`{"use_vlm": true}`. Remote VLM hosts are denied unless
`EGSI_ALLOW_REMOTE_VLM=1` is explicitly set. Keep surgical data local.

For optional local image observation, start a compatible VLM server separately
(install a vLLM build compatible with the host's CUDA/PyTorch setup):

```bash
vllm serve Qwen/Qwen3-VL-8B-Instruct --host 127.0.0.1 --port 8000
```

Then call `POST /api/observe-frame` with a local JPEG/PNG `image_path`. Returned
findings remain unreviewed model observations; this route neither updates the
unified state nor proposes/executes surgical tasks.

### CRF recordings and Gastro28 annotations

CRF recordings use segmented `events.jsonl` files with `type`, `elapsed_s`,
`timestamp`, and `data`. The adapter reads these files without importing or
changing CRF modules:

```bash
python -m egsi.cli --root . import-crf "../CRF/recordings/SESSION_ID" \
  --case-id S01 --at 120
```

This imports a snapshot at the requested recording elapsed time into the local
state/event store. It does not connect to hardware or send commands.

The dataset collector scans every case's `context/*.json` and paired
`context_frames/<context-stem>/*.jpg` files. It stores no copied images or raw
action text in the report:

```bash
python scripts/summarize_gastro28.py \
  "/run/media/yuxuanzhang/yuxuazha/Datasets/Gastro28" \
  --output docs/gastro28_annotation_summary.md \
  --json-output reports/gastro28_manifest.json
```

The checked-in [Gastro28 annotation summary](docs/gastro28_annotation_summary.md)
is a descriptive inventory of sparse context clips. It does not treat selected
annotations as a complete workflow, authoritative guidance, proof of task
completion, or ground-truth optimal actions. The optional JSON manifest records
every paired context-frame path without embedding or copying image bytes.

### Knowledge and evaluation

- Add guideline YAML records under `knowledge/guidelines/` with source/version
  references. The live guideline retriever includes only records whose
  `source.expert_reviewed` is `true`.
- Keep recorded demonstrations under the separate experience store; observed
  actions are not guidelines. Experience retrieval requires an explicit
  `/api/retrieve` request with `document_type: "experience"`.
- The default retriever is local lexical BM25 and works without model downloads.
  Optional dense indexing is available with `python -m egsi.cli --root . index
  --document-type guideline`; the first run loads the configured embedding model.
- Benchmark queries are JSONL rows with `query`, `relevant_ids`, and optional
  `document_type`, `procedure`, and `stage_id`. Run
  `python scripts/evaluate_retrieval.py queries.jsonl`.
- Run tests in the requested environment with `conda activate vlm` followed by
  `python -m pytest`.

For your **CRF Surgical Agentic System**, I recommend building a **hybrid, state-aware RAG system**, rather than a conventional PDF-to-vector-database chatbot.

Your goal is not simply to let Qwen3-VL answer questions about surgical guidelines. You want it to retrieve the right knowledge based on the current surgical situation, reason about the next task, interpret the surgeon's instructions, coordinate robotic assistants, and generate appropriate guidance.

That requires a slightly different RAG architecture.

## 1. My recommended architecture

I would use:

**Qwen3-VL-8B-Instruct + Hybrid RAG + Surgical Workflow Graph + Temporal Memory**

The four components have distinct responsibilities.

| Component | Responsibility | Recommended implementation |
|---|---|---|
| Qwen3-VL-8B-Instruct | Visual understanding and high-level reasoning | vLLM |
| Vector RAG | Retrieve relevant guideline passages and expert-reviewed knowledge | Qdrant + embedding model |
| Workflow Graph | Represent surgical stages, tasks, prerequisites and transitions | JSON/YAML initially |
| Temporal Memory | Track what has happened during the ongoing procedure | Structured event store + summaries |
| Safety Validator | Check task validity before any robot execution | Deterministic Python rules |

The important distinction is that **the workflow graph tells the agent which tasks are permissible, while RAG provides supporting knowledge and explanations**.

For example, suppose your existing temporal model predicts Stage 3 and your segmentation model detects the stomach, a grasper, and a partially visible vessel.

A conventional RAG system might search:

`Stage 3 gastrectomy guideline`

Your proposed system should construct a much richer retrieval query:

```json
{
  "procedure": "laparoscopic_gastrectomy",
  "current_stage": "stage_03",
  "stage_confidence": 0.91,
  "visible_anatomy": ["stomach", "grasper"],
  "uncertain_anatomy": ["LGA"],
  "recent_events": [
    "camera_repositioned",
    "target_partially_occluded"
  ],
  "surgeon_intent": null,
  "robot_status": {
    "endoscope": "idle",
    "scrub_nurse": "unavailable"
  }
}
```

The agent can then retrieve information relevant to the current stage, the observed anatomy, applicable workflow constraints, and available robot capabilities.

The retrieval results should be treated as **evidence**, not as permission to execute a surgical action.

---

# 2. Build three knowledge stores, not one

This is the most important architectural recommendation.

## Store A — Surgical Guideline Knowledge Base

**Purpose:** Answer what the surgical guideline requires.

Contents should include:

- Surgical stages and steps
- Anatomical landmarks
- Task prerequisites
- Completion criteria
- Important cautions
- Expected observations
- Permitted workflow transitions

This should be your first RAG database.

Each retrieved passage needs metadata identifying its source, procedure, stage, and version.

## Store B — Robot Capability Knowledge Base

**Purpose:** Answer what each robot is capable of doing.

This should primarily be a structured capability registry, not a vector database.

For example:

```yaml
robot: flexible_endoscope

skills:
  - name: track_target
    implemented: true
    requires:
      - camera_ready
      - tracking_target_available
      - rcm_enabled
      - flex_calibrated
    confirmation_required: true

  - name: adjust_view
    implemented: true
    requires:
      - robot_ready
    confirmation_required: true
```

The actual requirements must be populated from your validated CRF control interfaces; this is only an illustrative schema.

For the Scrub Nurse Robot, mark skills as unavailable until its API integration and execution feedback have been verified.

The VLM should never invent robot capabilities based on a retrieved document.

## Store C — Surgical Experience Memory

**Purpose:** Answer what happened in similar expert-reviewed cases.

Initially, this database can remain empty.

Later, you can populate it with:

- Expert surgical recordings
- Key decision points
- Observed anatomical conditions
- Expert-approved action descriptions
- Complications or deviations
- Outcomes and expert assessments
- Teaching notes

This becomes the foundation of your future **Experience-Grounded Surgical Mentor**.

I would not mix these records with authoritative guidelines. An expert's observed behavior is evidence of what occurred, not necessarily evidence of the best action.

# 3. Recommended technology stack

For your first implementation, I would use the following stack.

| Layer | Technology | Reason |
|---|---|---|
| VLM inference | Qwen3-VL-8B-Instruct | Your selected model |
| Model serving | vLLM | OpenAI-compatible API |
| Embeddings | Qwen3-Embedding-0.6B | Lightweight multilingual text embeddings |
| Vector database | Qdrant | Metadata filtering and hybrid retrieval |
| Keyword retrieval | BM25 | Exact matching of anatomical names and abbreviations |
| Reranking | Qwen3-Reranker-0.6B | Improve retrieval precision |
| Workflow representation | YAML / JSON | Simple, inspectable and version-controlled |
| Temporal state | Python + SQLite | Sufficient for an initial prototype |
| Agent orchestration | Python | Easy integration with CRF |
| Evaluation | pytest + custom benchmark | Reproducible experiments |

Qwen3-Embedding-0.6B produces 1024-dimensional embeddings and supports multilingual retrieval. Qwen also provides a 0.6B reranker, which makes this a convenient model family for a local deployment. [Hugging Face](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B/blob/main/README.md?code=true\&utm_source=chatgpt.com)

Qdrant supports dense retrieval, BM25-based lexical retrieval, metadata filtering and reciprocal rank fusion. This is particularly useful for surgical terminology, where semantic similarity alone may not reliably distinguish abbreviations such as LGA, RGA, CHA and PHA. [qdrant.tech](https://qdrant.tech/documentation/search-tuning/hybrid-search/?utm_source=chatgpt.com)

**One practical consideration:** Qwen3-VL-8B-Instruct is the generation model, not the embedding model. You should not use its text-generation output as your document embeddings.

---

# 4. How to prepare your surgical guideline

This is where I would spend the most effort initially.

## 4.1 Do not split the guideline into arbitrary 500-token chunks

Generic RAG tutorials often recommend splitting a PDF into fixed-size chunks with overlap.

For your application, this is not ideal.

A surgical guideline has a hierarchical structure:

```text
Procedure
    |
    +-- Stage
          |
          +-- Step
                |
                +-- Objective
                +-- Anatomical landmarks
                +-- Prerequisites
                +-- Expected observations
                +-- Completion criteria
                +-- Warnings
```

You should preserve that structure.

For example, create one document per surgical step, with smaller subdocuments only when a step contains several distinct concepts.

A possible directory structure:

```text
knowledge/
├── guidelines/
│   └── gastrectomy/
│       ├── source_documents/
│       ├── stages.yaml
│       ├── steps/
│       │   ├── stage_01_step_01.yaml
│       │   ├── stage_01_step_02.yaml
│       │   └── ...
│       └── workflow_graph.yaml
│
├── robot_capabilities/
│   ├── endoscope.yaml
│   └── scrub_nurse.yaml
│
├── experience/
│   ├── reviewed/
│   └── pending_review/
│
└── indexes/
```

### Example guideline record

The following is a schema example, not a clinically validated gastrectomy protocol:

```yaml
id: gastrectomy_stage_03_step_02

procedure: laparoscopic_gastrectomy
stage_id: stage_03
step_id: step_02

title: Anatomical exposure verification

objective: >
  Assess whether the required anatomical
  structures are sufficiently visible for
  the current workflow checkpoint.

anatomical_landmarks:
  - stomach
  - LGA

prerequisites:
  - current_stage_confirmed
  - relevant_visual_evidence_available

completion_criteria:
  - expert_defined_verification_completed

candidate_assistance:
  - endoscope_target_tracking
  - request_additional_visualization

requires_surgeon_confirmation: true

source:
  document_id: guideline_001
  section: "3.2"
  version: "1.0"
  expert_reviewed: false
```

For the real knowledge base, every clinical objective, prerequisite and completion criterion should come from a specific source and be reviewed by an appropriate surgical expert.

## 4.2 Store metadata with every chunk

A Qdrant payload might look like:

```json
{
  "chunk_id": "guideline_001_03_02",
  "document_type": "guideline",
  "procedure": "laparoscopic_gastrectomy",
  "stage_id": "stage_03",
  "step_id": "step_02",
  "anatomy": ["stomach", "LGA"],
  "text": "Source-derived guideline passage...",
  "source_document": "guideline_001",
  "source_section": "3.2",
  "version": "1.0",
  "expert_reviewed": true
}
```

This allows retrieval to filter by procedure, stage, source type and review status before semantic ranking.

I would also retain the original PDF or document and its page references, so the agent can cite the evidence supporting its recommendations.

---

# 5. Build the first RAG prototype

You can get a working baseline without LangChain or LlamaIndex.

I would start with plain Python because it makes retrieval, reasoning and validation easier to inspect.

## Step 1 — Install dependencies

```bash
conda create -n surgical-rag python=3.11 -y
conda activate surgical-rag

pip install \
    qdrant-client \
    sentence-transformers \
    openai \
    pyyaml \
    pydantic
```

For the first prototype, Qdrant can run in local embedded mode. You do not need Docker or a separate database server.

Later, you can move to a persistent Qdrant service without fundamentally changing the architecture.

## Step 2 — Deploy Qwen3-VL

The official model documentation supports serving Qwen3-VL through vLLM with an OpenAI-compatible API. [Hugging Face](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct/tree/main?utm_source=chatgpt.com)

```bash
pip install vllm
```

Then:

```bash
vllm serve Qwen/Qwen3-VL-8B-Instruct \
    --host 127.0.0.1 \
    --port 8000
```

You can test the server independently before integrating retrieval.

If you are deploying on a 12 GB GPU, you will likely need a quantized model and conservative context settings. An 8B model in BF16 alone requires roughly 16 GB for its weights, before accounting for vision processing and KV cache.

For a first deployment, I would keep the embedding model on CPU and reserve the GPU for Qwen3-VL.

## Step 3 — Create the vector database

Create `rag/index.py`:

```python
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

import yaml

from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer


COLLECTION = "surgical_guidelines"

client = QdrantClient(path="./data/qdrant")

embedder = SentenceTransformer(
    "Qwen/Qwen3-Embedding-0.6B",
    device="cpu",
)

dimension = embedder.get_sentence_embedding_dimension()

if not client.collection_exists(COLLECTION):
    client.create_collection(
        collection_name=COLLECTION,
        vectors_config=models.VectorParams(
            size=dimension,
            distance=models.Distance.COSINE,
        ),
    )


def load_documents(directory: str):
    documents = []

    for path in Path(directory).rglob("*.yaml"):
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if not isinstance(data, dict):
            continue

        # Keep only approved knowledge in the live index.
        if not data.get("source", {}).get("expert_reviewed", False):
            continue

        text = "\n".join(
            [
                f"Title: {data.get('title', '')}",
                f"Objective: {data.get('objective', '')}",
                "Prerequisites: "
                + ", ".join(data.get("prerequisites", [])),
                "Completion criteria: "
                + ", ".join(data.get("completion_criteria", [])),
            ]
        )

        documents.append(
            {
                "id": data["id"],
                "text": text,
                "procedure": data["procedure"],
                "stage_id": data["stage_id"],
                "step_id": data["step_id"],
                "source": data.get("source", {}),
            }
        )

    return documents


def build_index(directory: str):
    documents = load_documents(directory)

    if not documents:
        print("No approved documents found.")
        return

    texts = [d["text"] for d in documents]

    embeddings = embedder.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    points = []

    for document, embedding in zip(documents, embeddings):
        points.append(
            models.PointStruct(
                id=str(uuid5(NAMESPACE_URL, document["id"])),
                vector=embedding.tolist(),
                payload=document,
            )
        )

    client.upsert(
        collection_name=COLLECTION,
        points=points,
    )

    print(f"Indexed {len(points)} documents.")


if __name__ == "__main__":
    build_index("knowledge/guidelines")
```

This creates a basic dense-vector RAG index.

It deliberately excludes unreviewed clinical content from the live retrieval collection.

**Important:** The code assumes your YAML files follow the schema above. It is a starting implementation, not a production-ready ingestion pipeline.

## Step 4 — Implement retrieval

Create `rag/retriever.py`:

```python
from qdrant_client import models

from index import client, embedder, COLLECTION


def retrieve_guidelines(
    query: str,
    procedure: str,
    stage_id: str,
    top_k: int = 5,
):
    query_vector = embedder.encode(
        query,
        normalize_embeddings=True,
    ).tolist()

    results = client.query_points(
        collection_name=COLLECTION,
        query=query_vector,
        query_filter=models.Filter(
            must=[
                models.FieldCondition(
                    key="procedure",
                    match=models.MatchValue(value=procedure),
                ),
                models.FieldCondition(
                    key="stage_id",
                    match=models.MatchValue(value=stage_id),
                ),
            ]
        ),
        limit=top_k,
        with_payload=True,
    )

    return [
        {
            "score": point.score,
            **point.payload,
        }
        for point in results.points
    ]
```

You can now retrieve guideline passages relevant to the current surgical stage.

One limitation: strict stage filtering can exclude information about the preceding or following step. I would initially retrieve from the current stage plus its graph-defined neighboring stages, then compare that approach with current-stage-only retrieval.

---

# 6. Connect RAG to Qwen3-VL

The key is to combine three types of information:

1. **Current observation:** image, segmentation and stage prediction.
2. **Retrieved knowledge:** guideline passages.
3. **Structured state:** robot availability, history and surgeon intent.

A simplified example:

```python
import json

from openai import OpenAI

from rag.retriever import retrieve_guidelines


vlm = OpenAI(
    base_url="http://127.0.0.1:8000/v1",
    api_key="local",
)


def surgical_reasoning(state):
    query = (
        f"Procedure: {state['procedure']}. "
        f"Stage: {state['stage_id']}. "
        f"Visible anatomy: {state['visible_anatomy']}. "
        f"Current task: {state['current_task']}."
    )

    documents = retrieve_guidelines(
        query=query,
        procedure=state["procedure"],
        stage_id=state["stage_id"],
    )

    evidence = [
        {
            "id": doc["id"],
            "text": doc["text"],
            "source": doc["source"],
        }
        for doc in documents
    ]

    response = vlm.chat.completions.create(
        model="Qwen/Qwen3-VL-8B-Instruct",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a research prototype surgical "
                    "workflow assistant. Use only the supplied "
                    "evidence for guideline claims. "
                    "Do not invent clinical instructions. "
                    "Do not authorize robot execution. "
                    "When evidence is insufficient, request "
                    "clarification or additional observation. "
                    "Return a JSON object with keys: "
                    "proposed_task, evidence_ids, "
                    "uncertainty, requires_confirmation."
                ),
            },
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "surgical_state": state,
                        "retrieved_evidence": evidence,
                    },
                    ensure_ascii=False,
                ),
            },
        ],
        temperature=0,
        max_tokens=512,
    )

    return response.choices[0].message.content
```

This is a **text-state RAG baseline**. Although Qwen3-VL is multimodal, the example does not yet pass an image.

For the next iteration, attach the current endoscopic frame as an `image_url` content item, alongside the structured state and retrieved evidence. For temporal understanding, use a small selection of timestamped frames rather than sending every frame to the model.

Also, validate the returned JSON with Pydantic before using it elsewhere. A prompt requesting JSON does not guarantee syntactically valid or clinically appropriate output.

---

# 7. Upgrade from dense RAG to hybrid RAG

Once the baseline works, I would implement this retrieval pipeline:

```text
Current Surgical State
          |
          v
Structured Query Construction
          |
          v
Procedure / Stage / Source Filtering
          |
          +-------------------+
          |                   |
          v                   v
    Dense Retrieval      BM25 Retrieval
    Qwen3-Embedding      Exact Terminology
          |                   |
          +---------+---------+
                    |
                    v
             RRF Fusion
                    |
                    v
          Qwen3-Reranker-0.6B
                    |
                    v
           Top 3–5 Evidence
                    |
                    v
             Qwen3-VL-8B
```

This is particularly important for your anatomical terminology.

Consider the query:

> What is the relevant guideline when the LGA is partially visible?

Dense retrieval may find generally relevant passages about vascular exposure, while lexical retrieval helps preserve the exact term `LGA`.

Qdrant supports combining dense and sparse or BM25 retrieval through its Query API, including RRF fusion. [qdrant.tech](https://qdrant.tech/documentation/hybrid-queries/?utm_source=chatgpt.com)

I would implement hybrid retrieval only after measuring the dense baseline. For a small, highly structured guideline corpus, metadata filtering plus dense retrieval may already perform adequately.

---

# 8. Make the RAG state-aware

This is where your research becomes more interesting than conventional RAG.

I suggest separating retrieval into three queries.

### Query A — Current workflow

Retrieve the current guideline step, prerequisites, completion criteria and neighboring workflow nodes.

### Query B — Current observation

Retrieve knowledge relevant to the visible anatomy, observed tool interactions and uncertainty.

### Query C — Surgeon intent

Retrieve information relevant to the surgeon's spoken request, including permitted robot capabilities.

For example:

```python
queries = {
    "workflow": (
        "What are the objectives and completion "
        "criteria for the current workflow step?"
    ),

    "anatomy": (
        "What information is relevant to the "
        "currently observed anatomical structures?"
    ),

    "intent": (
        "What context is relevant to interpreting "
        "the surgeon's current request?"
    ),
}
```

The actual query should include the corresponding structured state values.

Retrieve separately, deduplicate the evidence and provide it to the VLM with source identifiers.

This makes it possible to evaluate which knowledge source contributed to a particular decision.

For the first version, I would use a fixed retrieval pipeline rather than allowing the VLM to autonomously perform unlimited searches. Agent-directed retrieval can be added after the deterministic baseline is established.

---

# 9. Add temporal memory separately

**Do not store every frame in Qdrant.**

Your CRF already records video, segmentation, stage predictions and task events. Use those recordings as the source of truth.

I recommend:

| Memory | Storage | Retention |
|---|---|---|
| Current surgical state | Python object | Latest valid observation |
| Recent events | In-memory deque | Last 1–5 minutes |
| Procedure history | SQLite | Entire current procedure |
| Long-term summaries | SQLite + optional vector index | Across procedures |
| Expert-reviewed experience | Separate Qdrant collection | Persistent |

The 1–5 minute window is an initial engineering choice, not a clinically established optimal duration.

A memory event might be:

```json
{
  "timestamp": 123.5,
  "event_type": "robot_task_completed",
  "robot": "endoscope",
  "task": "target_tracking",
  "result": "success",
  "source": "robot_controller"
}
```

Notice that this is different from:

```json
{
  "event_type": "workflow_step_completed",
  "result": "success"
}
```

The first can be established from robot feedback.

The second requires separate evidence that the clinical workflow step has actually been completed.

This distinction is essential for reliable surgical reasoning.

---

# 10. How I would evaluate your RAG

Since you want to publish a system paper, I would design the RAG evaluation from the beginning.

A useful initial benchmark would contain 100–200 expert-reviewed retrieval queries covering different stages, anatomical structures, ambiguous commands and missing-information cases.

The first evaluation should focus on retrieval quality independently of the VLM.

| Experiment | Metric |
|---|---|
| Dense retrieval | Recall@5, MRR |
| BM25 retrieval | Recall@5, MRR |
| Hybrid retrieval | Recall@5, nDCG@5 |
| Hybrid + reranker | Recall@5, nDCG@5 |
| Stage-aware retrieval | Relevant evidence recall |
| Retrieval with noisy stage predictions | Robustness under stage errors |

Then evaluate downstream reasoning:

| Configuration | Purpose |
|---|---|
| Qwen3-VL only | No-RAG baseline |
| Qwen3-VL + guideline text | Long-context baseline |
| Qwen3-VL + dense RAG | Semantic retrieval |
| Qwen3-VL + hybrid RAG | Semantic + exact terminology |
| Qwen3-VL + workflow graph | Structured procedural knowledge |
| Full state-aware RAG | Proposed system |

Measure next-task accuracy, evidence correctness, unsupported-claim rate, clarification behavior and invalid task proposal rate.

For robot-related decisions, evaluate the deterministic validator separately from the VLM.

A system that produces an unsafe proposal which is subsequently rejected is different from one that never produces the proposal. Both should be recorded.

---

# 11. Recommended implementation order

I would not start by building a sophisticated multi-agent framework.

For your current CRF deployment, this is the sequence I recommend:

| Stage | Implementation | Estimated effort |
|---|---|---|
| 1 | Deploy Qwen3-VL-8B-Instruct and test image inference | 1–2 days |
| 2 | Convert one guideline into structured YAML | 2–4 days |
| 3 | Build Qdrant dense retrieval | 1 day |
| 4 | Connect retrieval to Qwen3-VL | 1–2 days |
| 5 | Connect CRF segmentation and stage state | 2–3 days |
| 6 | Add BM25 and reranking | 2–3 days |
| 7 | Add temporal memory and evidence logging | 2–4 days |
| 8 | Run offline evaluation | 3–5 days |

These are approximate development estimates, assuming the source guideline is available and the existing CRF inference pipeline is working.

For the first milestone, I would aim for the following:

**Input:** One endoscopic frame, segmentation results, stage prediction, recent events and an expert-reviewed guideline.

**Output:** A structured next-task suggestion, supporting guideline references, uncertainty indicators and a confirmation requirement.

**Execution:** None. The system should initially run in shadow mode, logging its decisions without controlling robots or automatically delivering clinical advice.

Once that works reliably, you can add context-aware ASR, TTS guidance and supervised robot task orchestration.

---

## 12. One architectural decision I strongly recommend

Keep these three components independent:

**Qwen3-VL:** What does the current scene appear to show?

**RAG + Workflow Graph:** What does the verified procedural knowledge say?

**Safety and Authorization Layer:** Is the proposed action permitted and approved?

This separation makes the system easier to debug, benchmark and defend in a research paper.

It also gives you a natural path toward the future Experience-Grounded Surgical Mentor: the same retrieval infrastructure can later search expert-reviewed cases and educational knowledge without confusing them with authoritative surgical guidelines.

### My recommended MVP

For your first implementation, use:

**Qwen3-VL-8B-Instruct + Qwen3-Embedding-0.6B + Qdrant + YAML Workflow Graph + Python State Manager.**

Add Qwen3-Reranker-0.6B after establishing baseline retrieval quality.

The first concrete step should be to select **one authoritative laparoscopic gastrectomy guideline** and convert it into structured stages and steps with source references. That structured knowledge—not the choice of vector database—will determine how useful your Surgical RAG becomes.
