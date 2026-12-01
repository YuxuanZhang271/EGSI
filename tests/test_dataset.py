import json

from egsi.dataset import ACTION_TERMS, collect_dataset, render_markdown


def test_sparse_context_collector_keeps_case_phase_and_frame_references(tmp_path):
    case = tmp_path / "S01"
    (case / "context").mkdir(parents=True)
    frame_dir = case / "context_frames" / "000030"
    frame_dir.mkdir(parents=True)
    (frame_dir / "000000.jpg").write_bytes(b"")
    context = {
        "video": "S01.mp4",
        "fps": 30,
        "clip": {"start": 0, "end": 30, "center": 15, "context_seconds": 30},
        "phases": [{"phase_id": 2, "phase_name": "Hepatic artery exposure"}],
        "appear": [{"name": "Liver", "kind": "organ"}],
        "annotation": {
            "action": "The Curved grasper retracts tissue.",
            "intent": "Expose the tissue.",
            "tissue_state": "",
            "visibility": {"smoke": {"checked": True, "text": "Smoke noted."}},
        },
    }
    (case / "context" / "000030.json").write_text(json.dumps(context))

    summary = collect_dataset(tmp_path)
    report = render_markdown(summary)

    assert summary["case_count"] == 1
    assert summary["valid_context_count"] == 1
    assert summary["context_frame_count"] == 1
    assert summary["phase_summaries"][0]["phase"] == "Hepatic artery exposure"
    assert summary["phase_summaries"][0]["action_themes"] == [("retract", 1)]
    assert "S01/context_frames/000030/000000.jpg" in report
    assert "do not establish a complete procedure chronology" in report


def test_action_theme_does_not_count_stapler_tool_as_stapling():
    assert not ACTION_TERMS["staple"].search("The Stapler holds the Stomach.")
    assert ACTION_TERMS["staple"].search("The Stapler staples the tissue.")
