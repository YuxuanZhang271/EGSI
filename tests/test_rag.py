import yaml

from egsi.rag import HybridRetriever


def _write_document(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(value), encoding="utf-8")


def test_guideline_retrieval_requires_expert_review_and_separates_experience(tmp_path):
    _write_document(
        tmp_path / "guidelines" / "reviewed.yaml",
        {
            "id": "guide-1",
            "title": "Current stage observation",
            "procedure": "laparoscopic_gastrectomy",
            "stage_id": "phase_02",
            "objective": "Verify visibility using cited evidence.",
            "source": {"expert_reviewed": True, "document_id": "source-a"},
        },
    )
    _write_document(
        tmp_path / "guidelines" / "pending.yaml",
        {
            "id": "guide-2",
            "title": "Unreviewed tissue exposure",
            "procedure": "laparoscopic_gastrectomy",
            "objective": "Unreviewed wording.",
            "source": {"expert_reviewed": False},
        },
    )
    _write_document(
        tmp_path / "experience" / "case.yaml",
        {
            "id": "case-1",
            "document_type": "experience",
            "title": "Observed clip",
            "procedure": "laparoscopic_gastrectomy",
            "text": "Curved grasper retracts tissue in an observed clip.",
            "source": {"expert_reviewed": False, "case_id": "S01"},
        },
    )
    retriever = HybridRetriever(tmp_path)

    guideline_hits = retriever.retrieve("visibility evidence", document_type="guideline")
    experience_hits = retriever.retrieve("curved grasper", document_type="experience")

    assert [hit.evidence_id for hit in guideline_hits] == ["guide-1"]
    assert [hit.evidence_id for hit in experience_hits] == ["case-1"]
    assert experience_hits[0].review_status == "pending_review"


def test_dataset_observations_are_separate_from_guideline_retrieval(tmp_path):
    _write_document(
        tmp_path / "dataset_observations" / "a_unrelated.yaml",
        {
            "id": "unrelated",
            "document_type": "dataset_observation",
            "title": "Unrelated annotation",
            "procedure": "laparoscopic_gastrectomy",
            "text": "No matching terms are present here.",
            "source": {"expert_reviewed": False, "dataset_id": "Gastro28"},
        },
    )
    _write_document(
        tmp_path / "dataset_observations" / "phase.yaml",
        {
            "id": "gastro28-phase-hepatic-exposure",
            "document_type": "dataset_observation",
            "title": "Gastro28 annotation summary: hepatic artery exposure",
            "procedure": "laparoscopic_gastrectomy",
            "text": "Selected annotations mention hepatic artery exposure and retract.",
            "metadata": {
                "stage_ids": ["phase_02"],
                "clip_ref": "S21/context/049350.json",
            },
            "source": {"expert_reviewed": False, "dataset_id": "Gastro28"},
        },
    )
    retriever = HybridRetriever(tmp_path)

    guideline_hits = retriever.retrieve(
        "hepatic artery exposure", document_type="guideline"
    )
    observation_hits = retriever.retrieve(
        "hepatic artery exposure",
        document_type="dataset_observation",
        stage_id="phase_02",
    )
    wrong_stage_hits = retriever.retrieve(
        "hepatic artery exposure",
        document_type="dataset_observation",
        stage_id="phase_03",
    )

    assert guideline_hits == []
    assert wrong_stage_hits == []
    assert [hit.evidence_id for hit in observation_hits] == [
        "gastro28-phase-hepatic-exposure"
    ]
    assert observation_hits[0].document_type == "dataset_observation"
    assert observation_hits[0].review_status == "pending_review"
    assert observation_hits[0].metadata["clip_ref"] == "S21/context/049350.json"
