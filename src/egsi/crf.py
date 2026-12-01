"""Read-only adapter for the timestamped CRF JSONL recording format."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Iterator

from .models import Evidence, UnifiedSurgicalState, refresh_evidence_freshness

CRF_PHASE_NAMES = (
    "Duodenum transection",
    "Hepatic artery exposure",
    "Ligament incision",
    "Right gastric division",
    "Hepatic artery dissection",
    "Common hepatic dissection",
    "Coronary vein division",
)

SURGICAL_CATEGORY_NAMES = {
    1: "Common hepatic artery",
    2: "Proper hepatic artery",
    3: "Gastroduodenal artery",
    4: "Left gastric artery",
    5: "Right gastric artery",
    6: "Left gastric vein",
    7: "Right gastric vein",
    8: "Pancreas",
    9: "Duodenal stump",
    10: "Liver",
    11: "Gallbladder",
    12: "Curved grasper",
    13: "Straight grasper",
    14: "Irrigation tube",
    15: "Harmonic scalpel",
    16: "Stapler",
    17: "Hem-o-lok",
    18: "Gauze",
    19: "Endoscopic scissor",
    20: "Needle holder",
    21: "Needle",
    22: "Suture",
    23: "Falciform ligament",
    24: "Stomach",
    25: "Hemoloc applier",
    26: "Blood pool",
    27: "Ligasure",
}

ANATOMY_NAMES = {
    "common hepatic artery",
    "proper hepatic artery",
    "gastroduodenal artery",
    "left gastric artery",
    "right gastric artery",
    "left gastric vein",
    "right gastric vein",
    "pancreas",
    "duodenal stump",
    "liver",
    "gallbladder",
    "falciform ligament",
    "blood pool",
    "stomach",
}


def _parse_timestamp(value: Any, fallback: datetime | None = None) -> datetime:
    if isinstance(value, str):
        try:
            stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if stamp.tzinfo is not None:
                return stamp
        except ValueError:
            pass
    return fallback or datetime.now(timezone.utc)


def iter_crf_events(
    recording: str | Path, *, as_of_elapsed_s: float | None = None
) -> Iterator[dict[str, Any]]:
    """Yield complete, valid CRF events from one JSONL file or segmented session."""
    root = Path(recording)
    files = [root] if root.is_file() else sorted(root.glob("[0-9]*/events.jsonl"))
    for path in files:
        if path.name != "events.jsonl":
            continue
        with path.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                if not line.endswith("\n"):
                    continue  # CRF may be recording; match its viewer's partial-line rule.
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if (
                    not isinstance(row, dict)
                    or not isinstance(row.get("type"), str)
                    or not isinstance(row.get("data"), dict)
                    or not isinstance(row.get("elapsed_s"), (int, float))
                ):
                    continue
                if (
                    as_of_elapsed_s is not None
                    and float(row["elapsed_s"]) > as_of_elapsed_s
                ):
                    # Recorder output is chronological within the segmented session.
                    return
                yield {
                    **row,
                    "data": row["data"],
                    "_source_file": str(path),
                    "_line_number": line_number,
                }


def _confidence(record: dict[str, Any]) -> float | None:
    for key in ("confidence", "probability", "score", "prob"):
        value = record.get(key)
        if isinstance(value, (int, float)) and 0.0 <= value <= 1.0:
            return float(value)
    return None


def _detection_name(detection: Any) -> str | None:
    if isinstance(detection, str):
        return detection
    if not isinstance(detection, dict):
        return None
    for key in ("name", "label", "class_name", "classTitle", "category"):
        if isinstance(detection.get(key), str):
            return detection[key]
    class_id = detection.get("class_id")
    if isinstance(class_id, int):
        return SURGICAL_CATEGORY_NAMES.get(class_id)
    return None


def state_from_crf_events(
    events: Iterable[dict[str, Any]],
    *,
    case_id: str | None = None,
    as_of_elapsed_s: float | None = None,
) -> UnifiedSurgicalState:
    """Convert CRF stage/perception/robot/task records into a shared state snapshot."""
    phase: Evidence | None = None
    anatomy: dict[str, Evidence] = {}
    instruments: dict[str, Evidence] = {}
    intent: Evidence | None = None
    robot_status: dict[str, Any] = {}
    recent_events: list[Evidence] = []
    other: list[Evidence] = []
    source_timestamps: dict[str, datetime] = {}
    latest: datetime | None = None
    seen_any = False
    for event in events:
        if (
            as_of_elapsed_s is not None
            and float(event.get("elapsed_s", 0)) > as_of_elapsed_s
        ):
            continue
        seen_any = True
        data = event["data"]
        stamp = _parse_timestamp(event.get("timestamp"))
        latest = max(latest, stamp) if latest is not None else stamp
        kind = event["type"]
        source = f"CRF:{kind}"
        source_timestamps[source] = stamp

        if kind == "surgical_stage":
            top3 = data.get("top3") or []
            if top3:
                best = top3[0] if isinstance(top3[0], dict) else {}
                phase_id = best.get("id")
                name = best.get("name") or best.get("label")
                if not name and isinstance(phase_id, int):
                    if 1 <= phase_id <= len(CRF_PHASE_NAMES):
                        name = CRF_PHASE_NAMES[phase_id - 1]
                    elif phase_id == 0:
                        name = CRF_PHASE_NAMES[0]
                if name:
                    phase = Evidence(
                        category="phase",
                        value=name,
                        observed_at=stamp,
                        source=source,
                        provenance="model_inference",
                        confidence=_confidence(best),
                        source_ref=str(event.get("_source_file", "")),
                    )
                    other.append(
                        Evidence(
                            category="perception",
                            value={"top3": top3, "samples": data.get("samples")},
                            observed_at=stamp,
                            source=source,
                            provenance="model_inference",
                        )
                    )
        elif kind == "yolo":
            for detection in data.get("detections", []) or []:
                name = _detection_name(detection)
                if not name:
                    continue
                target = anatomy if name.casefold() in ANATOMY_NAMES else instruments
                category = "anatomy" if target is anatomy else "instrument"
                if isinstance(detection, dict):
                    compact_detection = {"name": name}
                    for key in ("class_id", "confidence", "bounds"):
                        if key in detection:
                            compact_detection[key] = detection[key]
                else:
                    compact_detection = {"name": name}
                target[name.casefold()] = Evidence(
                    category=category,
                    value=compact_detection,
                    observed_at=stamp,
                    source=source,
                    provenance="model_inference",
                    confidence=_confidence(detection) if isinstance(detection, dict) else None,
                )
            observation = data.get("observation")
            if observation:
                other.append(
                    Evidence(
                        category="perception",
                        value=observation,
                        observed_at=stamp,
                        source=source,
                        provenance="model_inference",
                    )
                )
        elif kind == "camera_frame":
            frame_record = {
                key: data.get(key)
                for key in (
                    "frame",
                    "captured_at",
                    "mode",
                    "category",
                    "width",
                    "height",
                    "image",
                    "raw_image",
                )
                if data.get(key) is not None
            }
            if frame_record:
                other.append(
                    Evidence(
                        category="perception",
                        value=frame_record,
                        observed_at=stamp,
                        source=source,
                        provenance="direct_observation",
                        source_ref=str(event.get("_source_file", "")),
                        notes="CRF frame metadata/reference; image bytes remain in the recording archive.",
                    )
                )
        elif kind == "state":
            robot_status = data.get("robot") or robot_status
            for subsystem in ("camera", "llm"):
                if data.get(subsystem) is not None:
                    other.append(
                        Evidence(
                            category="perception",
                            value=data[subsystem],
                            observed_at=stamp,
                            source=source,
                            provenance="direct_observation",
                        )
                    )
        elif kind == "llm":
            text = data.get("text") or data.get("transcript") or data.get("utterance")
            event_name = str(data.get("type", "")).casefold()
            is_final_transcript = (
                event_name.startswith(("transcript.", "transcription."))
                and (
                    data.get("is_final") is True
                    or event_name.endswith((".final", ".completed"))
                )
            )
            if (
                is_final_transcript
                and isinstance(text, str)
                and text.strip()
            ):
                intent = Evidence(
                    category="intent",
                    value=text.strip(),
                    observed_at=stamp,
                    source=source,
                    provenance="model_inference",
                    notes="Final ASR transcript; not a context-grounded surgeon intent.",
                )
            recent_events.append(
                Evidence(category="event", value=data, observed_at=stamp, source=source)
            )
        elif kind in ("task", "command", "command_result", "session_stop"):
            recent_events.append(
                Evidence(category="event", value={"type": kind, **data}, observed_at=stamp, source=source)
            )

    if not seen_any or latest is None:
        latest = datetime.now(timezone.utc)
    state = UnifiedSurgicalState(
        case_id=case_id,
        updated_at=latest,
        phase=phase,
        anatomy=list(anatomy.values()),
        instruments=list(instruments.values()),
        surgeon_intent=intent,
        robot_status=robot_status,
        recent_events=recent_events[-100:],
        other_observations=other[-200:],
        source_timestamps=source_timestamps,
    )
    return refresh_evidence_freshness(state, now=latest)


def load_crf_state(
    recording: str | Path,
    *,
    case_id: str | None = None,
    as_of_elapsed_s: float | None = None,
) -> UnifiedSurgicalState:
    return state_from_crf_events(
        iter_crf_events(recording, as_of_elapsed_s=as_of_elapsed_s),
        case_id=case_id,
        as_of_elapsed_s=as_of_elapsed_s,
    )
