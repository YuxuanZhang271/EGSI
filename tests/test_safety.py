from datetime import datetime, timezone

from egsi.models import Evidence, UnifiedSurgicalState
from egsi.safety import SafetyValidator
from egsi.workflow import WorkflowGraph


def _state():
    return UnifiedSurgicalState(
        updated_at=datetime.now(timezone.utc),
        phase=Evidence(
            category="phase",
            value="Hepatic artery exposure",
            observed_at=datetime.now(timezone.utc),
            source="test",
        ),
    )


def test_mvp_never_authorizes_execution_even_for_a_listed_candidate():
    workflow = WorkflowGraph(
        {
            "procedure": "laparoscopic_gastrectomy",
            "status": "expert_reviewed",
            "source": {"expert_reviewed": True},
            "nodes": [
                {
                    "id": "stage-a",
                    "title": "Hepatic artery exposure",
                    "candidate_tasks": ["request_visual_check"],
                }
            ],
            "transitions": [],
        }
    )

    result = SafetyValidator(workflow).validate("request_visual_check", _state())

    assert result.workflow_valid is True
    assert result.status == "shadow_only"
    assert result.permitted_for_execution is False


def test_unlisted_task_is_rejected():
    workflow = WorkflowGraph(
        {
            "procedure": "laparoscopic_gastrectomy",
            "nodes": [
                {"id": "stage-a", "title": "Hepatic artery exposure", "candidate_tasks": []}
            ],
            "transitions": [],
        }
    )

    result = SafetyValidator(workflow).validate("move_robot", _state())

    assert result.status == "rejected"
    assert result.workflow_valid is False
    assert result.permitted_for_execution is False
