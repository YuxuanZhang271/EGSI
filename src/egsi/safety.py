"""Deterministic proposal checks. This package deliberately has no execution path."""

from __future__ import annotations

from .models import UnifiedSurgicalState, ValidationResult
from .workflow import WorkflowGraph


class SafetyValidator:
    def __init__(self, workflow: WorkflowGraph, *, max_state_age_s: float = 10.0):
        self.workflow = workflow
        self.max_state_age_s = max_state_age_s

    def validate(
        self, proposed_task: str | None, state: UnifiedSurgicalState
    ) -> ValidationResult:
        reasons = ["EGSI MVP is shadow-only; no robot or clinical action can be authorized."]
        if not proposed_task:
            return ValidationResult(
                status="no_proposal",
                reasons=reasons + ["No task was proposed."],
            )

        phase_value = state.phase.value if state.phase else None
        phase_title = (
            phase_value
            if isinstance(phase_value, str)
            else (
                phase_value.get("name") or phase_value.get("label")
                if isinstance(phase_value, dict)
                else str(phase_value) if phase_value is not None else None
            )
        )
        node = self.workflow.by_title(phase_title)
        node_id = node.get("id") if node else None
        listed = proposed_task in self.workflow.candidate_tasks(node_id)
        if not listed:
            reasons.append(
                "The task is not listed as a candidate in the current workflow node."
            )
        reviewed = (
            self.workflow.status == "expert_reviewed"
            and self.workflow.source.get("expert_reviewed") is True
        )
        if not reviewed:
            reasons.append("The workflow graph is not expert-reviewed.")
        stale = state.is_stale(self.max_state_age_s)
        if stale:
            reasons.append("The unified state is stale.")
        preconditions_satisfied = True
        for condition in (node or {}).get("preconditions", []):
            if condition == "state_fresh":
                if stale:
                    preconditions_satisfied = False
            elif condition == "phase_available":
                if state.phase is None:
                    preconditions_satisfied = False
            else:
                preconditions_satisfied = False
                reasons.append(
                    f"Workflow precondition is not evaluated by this MVP: {condition}"
                )
        if (node or {}).get("safety_constraints"):
            preconditions_satisfied = False
            reasons.append("Workflow safety constraints need an expert-reviewed rule implementation.")

        valid = listed and reviewed and not stale and preconditions_satisfied

        return ValidationResult(
            proposed_task=proposed_task,
            workflow_valid=valid,
            status="shadow_only" if valid else "rejected",
            reasons=reasons,
        )
