#!/usr/bin/env python3
"""Build aggregate, non-normative knowledge records from Gastro28 annotations."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from egsi.dataset import collect_dataset


class _LiteralText(str):
    pass


class _KnowledgeDumper(yaml.SafeDumper):
    pass


_KnowledgeDumper.add_representer(
    _LiteralText,
    lambda dumper, value: dumper.represent_scalar(
        "tag:yaml.org,2002:str", value, style="|"
    ),
)


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")


def _format_counts(items: list[tuple[str, int]]) -> str:
    return ", ".join(f"{name} ({count})" for name, count in items) or "none identified"


def build_records(summary: dict, workflow: dict) -> list[dict]:
    """Turn phase aggregates into explicitly observational retrieval documents."""
    stage_ids = {
        str(node.get("title", "")).casefold(): str(node.get("id", ""))
        for node in workflow.get("nodes", [])
        if node.get("id") and node.get("title")
    }
    records = []
    for phase in summary["phase_summaries"]:
        title = str(phase["phase"])
        themes = list(phase.get("action_themes", []))
        anatomy = list(phase.get("anatomy_mentions", []))
        text = (
            f"In the local Gastro28 annotation copy, {phase['context_clips']} selected "
            f"context clips labelled “{title}” across {phase['cases']} cases. "
            f"{phase['action_text_clips']} of those clips had non-empty action annotation "
            f"text. Simple keyword matches in that text included: {_format_counts(themes)}. "
            f"Anatomy-name text matches included: {_format_counts(anatomy)}. "
            "These are sparse annotation co-occurrences, not a complete chronology, "
            "validated technique, completion criterion, clinical recommendation, or "
            "evidence that an observed action was correct."
        )
        records.append(
            {
                "schema_version": 1,
                "id": f"gastro28-phase-{_slug(title)}",
                "document_type": "dataset_observation",
                "status": "descriptive_observation_pending_source_validation",
                "title": f"Gastro28 annotation summary: {title}",
                "procedure": "laparoscopic_gastrectomy",
                "stage_id": stage_ids.get(title.casefold()) or None,
                "text": _LiteralText(text),
                "metadata": {
                    "phase_label": title,
                    "context_clip_count": phase["context_clips"],
                    "case_count": phase["cases"],
                    "clips_with_action_text": phase["action_text_clips"],
                    "action_text_keyword_matches": [
                        {"label": name, "clip_count": count} for name, count in themes
                    ],
                    "anatomy_text_matches": [
                        {"label": name, "clip_count": count} for name, count in anatomy
                    ],
                    "aggregation_method": (
                        "Existing EGSI Gastro28 collector; keyword matching on annotation text"
                    ),
                },
                "interpretation_boundary": [
                    "Gastro28 labels describe selected recorded clips, not a full procedure.",
                    "Counts are annotation coverage, not prevalence, duration, or recommended order.",
                    "Text-match themes are not independently verified against video.",
                    "These records must not be used as clinical guidance or proof of task completion.",
                ],
                "source": {
                    "dataset_id": "Gastro28",
                    "source_material": "context JSON phase and action annotations",
                    "dataset_release": "local copy; release and citation not yet verified",
                    "expert_reviewed": False,
                    "source_ref": "Gastro28 dataset documentation/citation to be confirmed",
                },
            }
        )
    return records


def build_clip_records(dataset_root: str | Path, workflow: dict) -> list[dict]:
    """Preserve text annotations verbatim, one local evidence record per clip."""
    root = Path(dataset_root).expanduser().resolve()
    stage_ids = {
        str(node.get("title", "")).casefold(): str(node.get("id", ""))
        for node in workflow.get("nodes", [])
        if node.get("id") and node.get("title")
    }
    case_dirs = sorted(
        (path for path in root.iterdir() if path.is_dir() and re.fullmatch(r"S\d+", path.name, re.I)),
        key=lambda path: (int(re.sub(r"\D", "", path.name)), path.name),
    )
    records = []
    for case_dir in case_dirs:
        for context_path in sorted((case_dir / "context").glob("*.json")):
            try:
                data = json.loads(context_path.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                continue
            if not isinstance(data, dict):
                continue

            annotation = data.get("annotation")
            annotation = annotation if isinstance(annotation, dict) else {}
            annotation_text = {
                key: value
                for key in ("action", "intent", "tissue_state", "free_text")
                if isinstance((value := annotation.get(key)), str) and value.strip()
            }
            visibility = annotation.get("visibility")
            visibility = visibility if isinstance(visibility, dict) else {}
            visibility_details = {
                flag: {
                    "checked": detail.get("checked"),
                    "text": detail.get("text", ""),
                }
                for flag in ("smoke", "bleeding", "occlusion")
                if isinstance((detail := visibility.get(flag)), dict)
            }
            visibility_has_content = any(
                item.get("checked") is True
                or (isinstance(item.get("text"), str) and item["text"].strip())
                for item in visibility_details.values()
            )
            appearance_labels = [
                str(item["name"])
                for item in data.get("appear", []) or []
                if isinstance(item, dict) and item.get("name")
            ]
            if not annotation_text and not visibility_has_content:
                continue

            phases = []
            for phase in data.get("phases", []) or []:
                if not isinstance(phase, dict) or not phase.get("phase_name"):
                    continue
                phases.append(
                    {
                        "id": phase.get("phase_id"),
                        "name": str(phase["phase_name"]).strip(),
                        "start": phase.get("start"),
                        "end": phase.get("end"),
                    }
                )
            phase_labels = list(dict.fromkeys(item["name"] for item in phases))
            matching_stage_ids = list(
                dict.fromkeys(
                    stage_ids[label.casefold()]
                    for label in phase_labels
                    if label.casefold() in stage_ids
                )
            )
            clip = data.get("clip")
            clip = clip if isinstance(clip, dict) else {}
            relative_ref = context_path.relative_to(root).as_posix()
            text_parts = [
                f"Source annotation record: {relative_ref}.",
                "Phase label(s): " + (", ".join(phase_labels) if phase_labels else "none recorded") + ".",
            ]
            for phase in phases:
                if isinstance(phase.get("start"), (int, float)) and isinstance(
                    phase.get("end"), (int, float)
                ):
                    text_parts.append(
                        f"Phase annotation interval: {phase['name']} "
                        f"{phase['start']}–{phase['end']} seconds within the context clip."
                    )
            if isinstance(clip.get("center"), (int, float)):
                text_parts.append(f"Clip center: {clip['center']} seconds.")
            if isinstance(clip.get("start"), (int, float)) and isinstance(
                clip.get("end"), (int, float)
            ):
                text_parts.append(
                    f"Context interval: {clip['start']}–{clip['end']} seconds."
                )
            for key, label in (
                ("action", "Action annotation"),
                ("intent", "Intent annotation"),
                ("tissue_state", "Tissue-state annotation"),
                ("free_text", "Free-text annotation"),
            ):
                if key in annotation_text:
                    text_parts.append(f"{label} (verbatim):\n{annotation_text[key]}")
            if visibility_has_content:
                details = []
                for flag, item in visibility_details.items():
                    if item.get("checked") is True or (
                        isinstance(item.get("text"), str) and item["text"].strip()
                    ):
                        details.append(
                            f"{flag}: checked={item.get('checked')!r}; "
                            f"note={str(item.get('text') or '').strip()!r}"
                        )
                text_parts.append(
                    "Visibility annotation fields (raw values; no clinical "
                    "interpretation): " + "; ".join(details)
                )
            if appearance_labels:
                text_parts.append("Appearance labels: " + ", ".join(appearance_labels) + ".")
            text_parts.append(
                "These are dataset annotations, not normative instructions. The local "
                "JSON does not identify an annotation author or establish that the text "
                "is a spoken transcript."
            )
            stage_id = matching_stage_ids[0] if len(matching_stage_ids) == 1 else None
            records.append(
                {
                    "schema_version": 1,
                    "id": f"gastro28-clip-{case_dir.name}-{context_path.stem}",
                    "document_type": "dataset_observation",
                    "status": "verbatim_annotation_pending_source_validation",
                    "title": (
                        f"Gastro28 clip annotation: "
                        f"{', '.join(phase_labels) if phase_labels else 'phase unlabelled'} "
                        f"({case_dir.name}, {context_path.stem})"
                    ),
                    "procedure": "laparoscopic_gastrectomy",
                    "stage_id": stage_id,
                    "text": _LiteralText("\n\n".join(text_parts)),
                    "phase_details": phases,
                    "metadata": {
                        "phase_labels": phase_labels,
                        "stage_ids": matching_stage_ids,
                        "clip_ref": relative_ref,
                        "clip_center_s": clip.get("center"),
                        "clip_start_s": clip.get("start"),
                        "clip_end_s": clip.get("end"),
                        "appearance_labels": appearance_labels,
                        "annotation_fields": sorted(annotation_text),
                        "visibility_annotations": visibility_details,
                    },
                    "source": {
                        "dataset_id": "Gastro28",
                        "source_material": "context JSON annotation",
                        "context_file": relative_ref,
                        "dataset_release": "local copy; release and citation not yet verified",
                        "expert_reviewed": False,
                        "source_ref": "Gastro28 dataset documentation/citation to be confirmed",
                    },
                }
            )
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset_root", type=Path)
    parser.add_argument(
        "--workflow",
        type=Path,
        default=ROOT / "knowledge" / "workflow_graph.yaml",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "knowledge" / "dataset_observations" / "gastro28",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite generated records already present in the output directory",
    )
    args = parser.parse_args()

    summary = collect_dataset(args.dataset_root)
    workflow = yaml.safe_load(args.workflow.read_text(encoding="utf-8")) or {}
    records = build_records(summary, workflow)
    clip_records = build_clip_records(args.dataset_root, workflow)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    written = skipped = 0
    for record, destination in (
        *((record, args.output_dir) for record in records),
        *((record, args.output_dir / "clips") for record in clip_records),
    ):
        path = destination / f"{record['id']}.yaml"
        if path.exists() and not args.force:
            skipped += 1
            continue
        destination.mkdir(parents=True, exist_ok=True)
        path.write_text(
            yaml.dump(
                record,
                Dumper=_KnowledgeDumper,
                sort_keys=False,
                allow_unicode=True,
            ),
            encoding="utf-8",
        )
        written += 1

    print(
        f"Built {written} Gastro28 observation records "
        f"({skipped} existing records skipped) in {args.output_dir}"
    )


if __name__ == "__main__":
    main()
