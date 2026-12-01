from datetime import datetime, timedelta, timezone

from egsi.models import Evidence, UnifiedSurgicalState
from egsi.state import StateManager


def test_state_manager_merges_latest_phase_and_deduplicates_entities():
    now = datetime.now(timezone.utc)
    manager = StateManager()
    manager.ingest(
        Evidence(
            category="phase",
            value="Hepatic artery exposure",
            observed_at=now,
            source="CRF:surgical_stage",
            confidence=0.8,
        )
    )
    manager.ingest(
        Evidence(
            category="anatomy",
            value={"name": "Liver", "confidence": 0.9},
            observed_at=now,
            source="CRF:yolo",
            confidence=0.9,
        )
    )
    manager.ingest(
        Evidence(
            category="anatomy",
            value={"name": "Liver", "confidence": 0.95},
            observed_at=now + timedelta(seconds=1),
            source="CRF:yolo",
            confidence=0.95,
        )
    )

    state = manager.snapshot()
    assert state.phase.value == "Hepatic artery exposure"
    assert len(state.anatomy) == 1
    assert state.anatomy[0].confidence == 0.95
    assert state.anatomy[0].freshness_s is not None


def test_merge_keeps_case_and_robot_snapshot():
    now = datetime.now(timezone.utc)
    manager = StateManager()
    snapshot = UnifiedSurgicalState(
        case_id="case-a",
        updated_at=now,
        robot_status={"endoscope": "ready"},
    )

    state = manager.merge(snapshot)

    assert state.case_id == "case-a"
    assert state.robot_status["endoscope"] == "ready"


def test_late_old_phase_does_not_overwrite_newer_phase():
    now = datetime.now(timezone.utc)
    manager = StateManager()
    manager.ingest(
        Evidence(
            category="phase",
            value="Common hepatic dissection",
            observed_at=now,
            source="CRF:surgical_stage",
        )
    )
    manager.ingest(
        Evidence(
            category="phase",
            value="Hepatic artery exposure",
            observed_at=now - timedelta(seconds=5),
            source="delayed_worker",
        )
    )

    assert manager.snapshot().phase.value == "Common hepatic dissection"
