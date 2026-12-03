"""Application service shared by the CLI and the loopback HTTP API."""

from __future__ import annotations

from pathlib import Path

from .models import UnifiedSurgicalState, jsonable, refresh_evidence_freshness, utc_now
from .rag import HybridRetriever
from .safety import SafetyValidator
from .store import SQLiteEventStore
from .supervisor import SurgicalSupervisor
from .workflow import WorkflowGraph


class EGSIService:
    def __init__(
        self,
        *,
        root: str | Path,
        db_path: str | Path | None = None,
        qdrant_path: str | Path | None = None,
    ):
        self.root = Path(root).resolve()
        self.store = SQLiteEventStore(
            db_path or self.root / "data" / "egsi.sqlite3"
        )
        self.workflow = WorkflowGraph.load(
            self.root / "knowledge" / "workflow_graph.yaml"
        )
        self.retriever = HybridRetriever(
            self.root / "knowledge",
            qdrant_path=qdrant_path or self.root / "data" / "qdrant",
        )
        self.validator = SafetyValidator(self.workflow)
        self.supervisor = SurgicalSupervisor(
            workflow=self.workflow,
            retriever=self.retriever,
            validator=self.validator,
        )

    def current_state(self) -> UnifiedSurgicalState:
        return self.store.load_state()

    def update_state(self, state: UnifiedSurgicalState) -> UnifiedSurgicalState:
        state = refresh_evidence_freshness(state, now=utc_now())
        state.autonomy_mode = "shadow"
        self.store.save_state(state)
        self.store.append(
            "state_update",
            state.model_dump(mode="json"),
            source="egsi_api",
            timestamp=state.updated_at,
        )
        return state

    def decide(
        self,
        state: UnifiedSurgicalState | None = None,
        *,
        image_path: str | Path | None = None,
        use_vlm: bool = False,
    ) -> dict:
        snapshot = state or self.current_state()
        decision, details = self.supervisor.decide(
            snapshot, image_path=image_path, use_vlm=use_vlm
        )
        self.store.append(
            "supervisor_decision",
            {"decision": jsonable(decision), **details},
            source="egsi_supervisor",
            timestamp=decision.created_at,
        )
        return {"decision": jsonable(decision), **details}

    def retrieve(
        self,
        query: str,
        *,
        document_type: str,
        top_k: int = 5,
        stage_id: str | None = None,
    ) -> list[dict]:
        if document_type not in ("guideline", "experience", "dataset_observation"):
            raise ValueError(
                "document_type must be guideline, experience, or dataset_observation"
            )
        if stage_id is not None and not isinstance(stage_id, str):
            raise ValueError("stage_id must be a string")
        records = self.retriever.retrieve(
            query,
            document_type=document_type,
            procedure="laparoscopic_gastrectomy",
            stage_id=stage_id or None,
            top_k=top_k,
        )
        self.store.append(
            "retrieval",
            {
                "query": query,
                "document_type": document_type,
                "stage_id": stage_id or None,
                "evidence_ids": [record.evidence_id for record in records],
            },
        )
        return [record.model_dump(mode="json") for record in records]

    def observe_frame(self, image_path: str | Path) -> dict:
        observation = self.supervisor.vlm.observe_frame(image_path)
        self.store.append(
            "visual_observation",
            observation,
            source="local_vlm",
        )
        return observation

    def validate(self, proposed_task: str | None) -> dict:
        result = self.validator.validate(proposed_task, self.current_state())
        return result.model_dump(mode="json")
