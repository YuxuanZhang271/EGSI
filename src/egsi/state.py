"""Deterministic state aggregation for timestamped source observations."""

from __future__ import annotations

from datetime import datetime, timezone
from .models import Evidence, UnifiedSurgicalState


class StateManager:
    """Merge evidence without erasing source, confidence, or freshness."""

    def __init__(self, initial: UnifiedSurgicalState | None = None):
        self._state = initial or UnifiedSurgicalState()
        self._has_observations = bool(
            self._state.phase
            or self._state.anatomy
            or self._state.instruments
            or self._state.surgeon_intent
            or self._state.robot_status
            or self._state.recent_events
            or self._state.other_observations
        )

    @staticmethod
    def _entity_key(evidence: Evidence) -> str:
        value = evidence.value
        if isinstance(value, dict):
            for key in ("name", "label", "class_name", "classTitle", "id"):
                if value.get(key) is not None:
                    return str(value[key]).casefold()
        return str(value).casefold()

    @staticmethod
    def _freshness(evidence: Evidence, now: datetime) -> Evidence:
        evidence.freshness_s = max(
            0.0, (now - evidence.observed_at.astimezone(timezone.utc)).total_seconds()
        )
        return evidence

    def ingest(self, evidence: Evidence, *, received_at: datetime | None = None) -> UnifiedSurgicalState:
        received = received_at or datetime.now(timezone.utc)
        evidence = self._freshness(evidence.model_copy(deep=True), received)
        state = self._state.model_copy(deep=True)
        state.updated_at = (
            max(state.updated_at, evidence.observed_at)
            if self._has_observations
            else evidence.observed_at
        )
        latest_from_source = state.source_timestamps.get(evidence.source)
        if latest_from_source is None or evidence.observed_at >= latest_from_source:
            state.source_timestamps[evidence.source] = evidence.observed_at

        if evidence.category == "phase":
            if state.phase is None or evidence.observed_at >= state.phase.observed_at:
                state.phase = evidence
        elif evidence.category == "anatomy":
            values = {self._entity_key(item): item for item in state.anatomy}
            key = self._entity_key(evidence)
            old = values.get(key)
            if old is None or evidence.observed_at >= old.observed_at:
                values[key] = evidence
            state.anatomy = list(values.values())
        elif evidence.category == "instrument":
            values = {self._entity_key(item): item for item in state.instruments}
            key = self._entity_key(evidence)
            old = values.get(key)
            if old is None or evidence.observed_at >= old.observed_at:
                values[key] = evidence
            state.instruments = list(values.values())
        elif evidence.category == "intent":
            if (
                state.surgeon_intent is None
                or evidence.observed_at >= state.surgeon_intent.observed_at
            ):
                state.surgeon_intent = evidence
        elif evidence.category == "robot":
            key = evidence.source
            if latest_from_source is None or evidence.observed_at >= latest_from_source:
                state.robot_status[key] = evidence.value
        elif evidence.category == "event":
            state.recent_events = (state.recent_events + [evidence])[-100:]
        else:
            state.other_observations = (state.other_observations + [evidence])[-200:]

        self._state = state
        self._has_observations = True
        return state.model_copy(deep=True)

    def merge(self, update: UnifiedSurgicalState) -> UnifiedSurgicalState:
        """Merge one source snapshot, using its evidence times to preserve ordering."""
        for evidence in (
            ([update.phase] if update.phase else [])
            + update.anatomy
            + update.instruments
            + ([update.surgeon_intent] if update.surgeon_intent else [])
            + update.recent_events
            + update.other_observations
        ):
            self.ingest(evidence)
        if update.robot_status:
            state = self._state.model_copy(deep=True)
            state.robot_status.update(update.robot_status)
            state.updated_at = (
                max(state.updated_at, update.updated_at)
                if self._has_observations
                else update.updated_at
            )
            state.source_timestamps["merged_robot_snapshot"] = update.updated_at
            self._state = state
            self._has_observations = True
        merged = self._state.model_copy(deep=True)
        merged.case_id = update.case_id or merged.case_id
        merged.procedure = update.procedure or merged.procedure
        return merged

    def snapshot(self) -> UnifiedSurgicalState:
        return self._state.model_copy(deep=True)
