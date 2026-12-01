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
