from egsi.crf import state_from_crf_events


def test_crf_events_merge_phase_perception_and_robot_state():
    events = [
        {
            "type": "state",
            "elapsed_s": 0.0,
            "timestamp": "2026-11-30T12:00:00+00:00",
            "data": {"robot": {"ready": True}, "camera": {"mode": "full"}},
        },
        {
            "type": "surgical_stage",
            "elapsed_s": 1.0,
            "timestamp": "2026-11-30T12:00:01+00:00",
            "data": {
                "top3": [{"id": 2, "prob": 0.82}],
                "samples": 20,
            },
        },
        {
            "type": "yolo",
            "elapsed_s": 1.1,
            "timestamp": "2026-11-30T12:00:01.100000+00:00",
            "data": {
                "detections": [
                    {"class_id": 24, "confidence": 0.9, "bounds": [0, 0, 10, 10]},
                    {"class_id": 12, "confidence": 0.8, "bounds": [1, 1, 9, 9]},
                ],
                "observation": {"target_found": True},
            },
        },
        {
            "type": "camera_frame",
            "elapsed_s": 1.2,
            "timestamp": "2026-11-30T12:00:01.200000+00:00",
            "data": {
                "frame": 42,
                "captured_at": 123.4,
                "mode": "full",
                "width": 1920,
                "height": 1080,
                "image": {
                    "path": "00000/camera.mjpeg",
                    "offset_bytes": 42,
                    "length_bytes": 1024,
                },
            },
        },
    ]

    state = state_from_crf_events(events, case_id="demo")

    assert state.case_id == "demo"
    assert state.phase.value == "Hepatic artery exposure"
    assert state.phase.confidence == 0.82
    assert abs(state.phase.freshness_s - 0.2) < 1e-6
    assert state.robot_status == {"ready": True}
    assert [item.value["name"] for item in state.anatomy] == ["Stomach"]
    assert [item.value["name"] for item in state.instruments] == ["Curved grasper"]
    assert len(state.other_observations) == 4
    assert state.other_observations[-1].value["image"]["path"] == "00000/camera.mjpeg"


def test_old_recording_timestamp_is_not_replaced_by_import_time():
    events = [
        {
            "type": "surgical_stage",
            "elapsed_s": 0,
            "timestamp": "2020-01-01T00:00:00+00:00",
            "data": {"top3": [{"id": 1, "name": "Duodenum transection", "prob": 0.7}]},
        }
    ]

    state = state_from_crf_events(events)

    assert state.updated_at.isoformat() == "2020-01-01T00:00:00+00:00"
    assert state.is_stale(max_age_s=10)


def test_only_final_asr_transcript_becomes_intent_evidence():
    events = [
        {
            "type": "llm",
            "elapsed_s": 1,
            "timestamp": "2026-11-30T12:00:01+00:00",
            "data": {
                "type": "command.final",
                "is_final": True,
                "text": "Move forward.",
                "command": "move_forward",
            },
        },
        {
            "type": "llm",
            "elapsed_s": 2,
            "timestamp": "2026-11-30T12:00:02+00:00",
            "data": {
                "type": "transcript.partial",
                "is_final": False,
                "text": "look lef",
            },
        },
        {
            "type": "llm",
            "elapsed_s": 3,
            "timestamp": "2026-11-30T12:00:03+00:00",
            "data": {
                "type": "transcript.final",
                "is_final": True,
                "text": "Look left.",
            },
        },
    ]

    state = state_from_crf_events(events)

    assert state.surgeon_intent.value == "Look left."
    assert state.surgeon_intent.provenance == "model_inference"
    assert "not a context-grounded" in state.surgeon_intent.notes
