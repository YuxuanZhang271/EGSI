import json
from threading import Thread
from urllib.request import Request, urlopen

import pytest

from egsi.demo_web import DemoEngine, DemoRequestHandler
from http.server import ThreadingHTTPServer
from egsi.demo_web import (
    AnnotationIndex,
    DemoError,
    DatasetPhaseKnowledge,
    LocalVLM,
    VideoCatalog,
    _case_and_offset,
    _polygon_centroid,
    _target_candidates,
)
from egsi.speech import SpeechService


def test_video_identity_parses_case_and_extract_offset():
    assert _case_and_offset("extract/S08_start10_dur30s.mp4") == ("S08", 10.0)
    assert _case_and_offset("S08.mp4") == ("S08", 0.0)
    assert _case_and_offset("misc-video.mp4") == (None, 0.0)


def test_polygon_centroid_and_workspace_candidate():
    assert _polygon_centroid([[0, 0], [4, 0], [4, 2], [0, 2]]) == (2.0, 1.0)
    detections = [
        {
            "class_id": 12,
            "label": "Curved grasper",
            "confidence": 0.8,
            "bounds": [10, 10, 30, 30],
            "center_px": [20.0, 20.0],
            "center_norm": [0.2, 0.2],
            "polygon": [],
        },
        {
            "class_id": 15,
            "label": "Harmonic scalpel",
            "confidence": 0.6,
            "bounds": [50, 20, 70, 40],
            "center_px": [60.0, 30.0],
            "center_norm": [0.6, 0.3],
            "polygon": [],
        },
        {
            "class_id": 8,
            "label": "Pancreas",
            "confidence": 0.9,
            "bounds": [20, 30, 80, 80],
            "center_px": [50.0, 55.0],
            "center_norm": [0.5, 0.55],
            "polygon": [],
        },
    ]

    candidates = _target_candidates(detections, 100, 100)

    assert candidates[0]["id"] == "workspace_centroid"
    assert set(candidates[0]["basis_labels"]) == {"Curved grasper", "Harmonic scalpel"}
    assert candidates[0]["x_norm"] == pytest.approx(
        (20 * 0.8 + 60 * 0.6) / 1.4 / 100, abs=1e-5
    )
    assert all(candidate["id"] != "tool_center_3" for candidate in candidates)


def test_vlm_guidance_is_restricted_to_valid_candidates_and_instrument_labels():
    candidate = {
        "id": "workspace_centroid",
        "label": "instrument-mask center",
        "x_px": 100.0,
        "y_px": 200.0,
        "x_norm": 0.5,
        "y_norm": 0.5,
        "basis_labels": ["Curved grasper"],
    }
    checked = LocalVLM._validate_guidance(
        {
            "endoscope": {
                "target_object": "Harmonic scalpel",
                "target_candidate_id": "workspace_centroid",
                "confidence": 0.82,
                "rationale": "The tools converge around this point.",
            },
            "scrub_nurse": {
                "candidate_instrument": "Harmonic scalpel",
                "confidence": 1.2,
                "alternatives": ["Gauze", "invented instrument"],
            },
            "llm_guidance": {
                "asr_context_hints": ["Harmonic scalpel"],
                "clarification_question": "Can you repeat the instrument name?",
            },
        },
        [candidate],
        ["Curved grasper", "Harmonic scalpel"],
        ["Harmonic scalpel", "Gauze"],
    )
    assert checked["endoscope"]["target_point"] == candidate
    assert checked["endoscope"]["target_object"] == "Harmonic scalpel"
    assert checked["scrub_nurse"]["candidate_instrument"] == "Harmonic scalpel"
    assert checked["scrub_nurse"]["confidence"] is None
    assert checked["scrub_nurse"]["alternatives"] == ["Gauze"]
    assert checked["requires_human_review"] is True
    assert checked["execution_authorized"] is False
    with pytest.raises(DemoError):
        LocalVLM("https://example.com/v1", "remote-model")._validate_endpoint()


def test_catalog_rejects_paths_outside_configured_video_root(tmp_path):
    root = tmp_path / "videos"
    (root / "extract").mkdir(parents=True)
    (root / "extract" / "S08_start10_dur30s.mp4").write_bytes(b"demo")
    catalog = VideoCatalog(root)

    assert catalog.list()[0]["case_id"] == "S08"
    with pytest.raises(DemoError):
        catalog.path("../secret.mp4")


def test_annotation_index_returns_nearest_phase_context(tmp_path):
    context = tmp_path / "S08" / "context" / "000030.json"
    context.parent.mkdir(parents=True)
    context.write_text(
        json.dumps(
            {
                "clip": {"start": 0, "end": 60, "center": 30},
                "phases": [{"phase_name": "Hepatic artery exposure"}],
                "annotation": {
                    "action": "A grasper retracts tissue near the artery.",
                    "intent": "Expose the artery.",
                    "tissue_state": "",
                    "free_text": "",
                },
                "appear": [{"name": "Curved grasper"}],
            }
        ),
        encoding="utf-8",
    )

    results = AnnotationIndex(tmp_path).nearby("S08", 45)

    assert len(results) == 1
    assert results[0]["phase_labels"] == ["Hepatic artery exposure"]
    assert results[0]["distance_s"] == 0


def test_phase_knowledge_returns_observation_not_guidance(tmp_path):
    root = tmp_path / "dataset_observations" / "gastro28"
    root.mkdir(parents=True)
    (root / "gastro28-phase-hepatic-artery-exposure.yaml").write_text(
        "id: gastro28-phase-hepatic-artery-exposure\n"
        "document_type: dataset_observation\n"
        "status: descriptive_observation_pending_source_validation\n"
        "title: 'Gastro28 annotation summary: Hepatic artery exposure'\n"
        "text: Selected clips mention retracting and separating tissue.\n"
        "source:\n  expert_reviewed: false\n",
        encoding="utf-8",
    )

    observations = DatasetPhaseKnowledge(tmp_path).for_predictions(
        [
            {
                "top3": [
                    {
                        "name": "Hepatic artery exposure",
                        "prob": 0.9,
                    }
                ]
            }
        ]
    )

    assert observations[0]["source_type"] == "dataset_observation"
    assert observations[0]["expert_reviewed"] is False
    assert observations[0]["model_probability"] == 0.9


def test_video_route_serves_browser_byte_ranges(tmp_path):
    root = tmp_path / "videos"
    root.mkdir()
    video_bytes = b"0123456789"
    (root / "S08.mp4").write_bytes(video_bytes)
    engine = DemoEngine(
        video_root=root,
        annotation_root=tmp_path / "annotations",
        vlm_base_url="http://127.0.0.1:8000/v1",
        vlm_model="test-model",
        asr_python=None,
        knowledge_root=tmp_path / "knowledge",
    )
    server = ThreadingHTTPServer(("127.0.0.1", 0), DemoRequestHandler)
    server.demo = engine
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_port}"
    request = Request(
        f"{base_url}/api/video?id=S08.mp4",
        headers={"Range": "bytes=2-5"},
    )
    try:
        with urlopen(f"{base_url}/") as response:
            page = response.read().decode("utf-8")
        with urlopen(request) as response:
            body = response.read()
            status = response.status
            content_range = response.headers["Content-Range"]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    assert "Flexible endoscope guidance" in page
    assert status == 206
    assert content_range == "bytes 2-5/10"
    assert body == video_bytes[2:6]


def test_speech_task_events_are_display_only_and_map_crf_task_names():
    service = SpeechService(enabled=False)
    service._publish(
        {
            "type": "command.final",
            "segment_id": 7,
            "status": "EXECUTE",
            "resolved": True,
            "execute": True,
            "slots": {"I": "bend", "T": "none", "P": "up"},
        }
    )

    row = service.snapshot()["events"][-1]

    assert row["task_id"] == 5
    assert row["task_name"] == "Look up"
    assert row["execution_authorized"] is False
    assert not any("dispatch" in key for key in row)


def test_speech_stop_events_are_labeled_but_never_dispatched():
    service = SpeechService(enabled=False)
    service._publish({"type": "transcript.partial", "segment_id": 1, "text": "Stop"})
    service._publish(
        {
            "type": "command.final",
            "source": "acoustic_stop",
            "segment_id": 1,
            "status": "EXECUTE",
            "resolved": True,
            "execute": True,
            "slots": {"I": "stop", "T": "none", "P": "none"},
        }
    )

    text_stop, audio_stop = service.snapshot()["events"]
    assert (text_stop["task_id"], text_stop["stop_path"]) == (0, "text")
    assert (audio_stop["task_id"], audio_stop["stop_path"]) == (0, "audio")
    assert text_stop["execution_authorized"] is False
    assert audio_stop["execution_authorized"] is False


def test_speech_displays_unresolved_task_candidate_without_authorizing_it():
    service = SpeechService(enabled=False)
    service._publish(
        {
            "type": "command.final",
            "status": "CLARIFY",
            "resolved": False,
            "execute": False,
            "clarification_required": True,
            "question": "Which direction?",
            "slots": {"I": "move", "T": "none", "P": "forward"},
        }
    )

    row = service.snapshot()["events"][-1]

    assert row["candidate_task_id"] == 1
    assert row["candidate_task_name"] == "Go forward"
    assert "task_id" not in row
    assert row["execution_authorized"] is False
