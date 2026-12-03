"""Shared, provenance-aware contracts for EGSI state and decisions."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class EGSIModel(BaseModel):
    model_config = ConfigDict(extra="allow", validate_assignment=True)


class Evidence(EGSIModel):
    """One timestamped observation or inference with its provenance attached."""

    evidence_id: str = Field(default_factory=lambda: str(uuid4()))
    category: Literal[
        "phase", "anatomy", "instrument", "intent", "robot", "event", "perception"
    ]
    value: Any
    observed_at: datetime
    source: str
    provenance: Literal["direct_observation", "model_inference", "dataset_annotation", "prior"] = (
        "direct_observation"
    )
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    freshness_s: float | None = Field(default=None, ge=0.0)
    source_ref: str | None = None
    notes: str | None = None

    @field_validator("observed_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("observed_at must include a timezone")
        return value


class UnifiedSurgicalState(EGSIModel):
    """The current shared state; missing inputs remain missing rather than guessed."""

    procedure: str = "laparoscopic_gastrectomy"
    case_id: str | None = None
    updated_at: datetime = Field(default_factory=utc_now)
    phase: Evidence | None = None
    anatomy: list[Evidence] = Field(default_factory=list)
    instruments: list[Evidence] = Field(default_factory=list)
    surgeon_intent: Evidence | None = None
    robot_status: dict[str, Any] = Field(default_factory=dict)
    recent_events: list[Evidence] = Field(default_factory=list)
    other_observations: list[Evidence] = Field(default_factory=list)
    source_timestamps: dict[str, datetime] = Field(default_factory=dict)
    autonomy_mode: Literal["shadow"] = "shadow"

    @field_validator("updated_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("updated_at must include a timezone")
        return value

    def age_seconds(self, now: datetime | None = None) -> float:
        current = now or utc_now()
        return max(0.0, (current - self.updated_at).total_seconds())

    def is_stale(self, max_age_s: float = 10.0, now: datetime | None = None) -> bool:
        return self.age_seconds(now) > max_age_s


class RetrievedEvidence(EGSIModel):
    evidence_id: str
    document_type: Literal[
        "guideline", "experience", "dataset_observation", "capability"
    ]
    text: str
    source: dict[str, Any] = Field(default_factory=dict)
    score: float = 0.0
    review_status: Literal["reviewed", "pending_review", "unreviewed"] = "unreviewed"
    metadata: dict[str, Any] = Field(default_factory=dict)


class SupervisorDecision(EGSIModel):
    decision_id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=utc_now)
    current_phase: str | None = None
    proposed_task: str | None = None
    rationale: str = ""
    evidence_ids: list[str] = Field(default_factory=list)
    uncertainty: list[str] = Field(default_factory=list)
    needs_clarification: bool = True
    requires_confirmation: bool = True
    execution_authorized: Literal[False] = False
    mode: Literal["shadow"] = "shadow"

    @field_validator("created_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("created_at must include a timezone")
        return value


class ValidationResult(EGSIModel):
    proposed_task: str | None = None
    workflow_valid: bool = False
    permitted_for_execution: Literal[False] = False
    status: Literal["shadow_only", "rejected", "no_proposal"]
    reasons: list[str] = Field(default_factory=list)
    requires_surgeon_confirmation: Literal[True] = True


def jsonable(value: Any) -> Any:
    """Return strict JSON-compatible values for SQLite and HTTP responses."""
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc).isoformat()
    if isinstance(value, dict):
        return {str(key): jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(item) for item in value]
    if hasattr(value, "item"):
        return jsonable(value.item())
    return value


def refresh_evidence_freshness(
    state: UnifiedSurgicalState, *, now: datetime | None = None
) -> UnifiedSurgicalState:
    """Return a copy with per-observation age computed against the supplied clock."""
    current = now or utc_now()
    result = state.model_copy(deep=True)
    evidence_items = (
        ([result.phase] if result.phase else [])
        + result.anatomy
        + result.instruments
        + ([result.surgeon_intent] if result.surgeon_intent else [])
        + result.recent_events
        + result.other_observations
    )
    for evidence in evidence_items:
        evidence.freshness_s = max(
            0.0,
            (current - evidence.observed_at.astimezone(timezone.utc)).total_seconds(),
        )
    return result
