"""Sparse Gastro28 annotation inventory and descriptive procedure summarizer."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Any

ACTION_TERMS = {
    "retract": re.compile(r"\bretract\w*\b", re.I),
    "separate/dissect": re.compile(r"\b(?:separat\w*|dissect\w*)\b", re.I),
    "cut/divide": re.compile(r"\b(?:cut\w*|divid\w*|transect\w*)\b", re.I),
    "clip/hem-o-lok": re.compile(
        r"\b(?:clip\w*|hem[\s-]?o[\s-]?lok|hemoloc)\b", re.I
    ),
    "staple": re.compile(r"\bstapl(?:e|es|ed|ing)\b", re.I),
    "grasp/hold": re.compile(r"\b(?:grasp(?!er)\w*|hold\w*)\b", re.I),
    "lift": re.compile(r"\blift\w*\b", re.I),
    "place": re.compile(r"\bplac\w*\b", re.I),
    "clean/remove": re.compile(r"\b(?:clean\w*|remov\w*|wipe\w*)\b", re.I),
    "irrigate/absorb": re.compile(r"\b(?:irrigat\w*|absorb\w*)\b", re.I),
}

ANATOMY_TERMS = (
    "Common hepatic artery",
    "Proper hepatic artery",
    "Gastroduodenal artery",
    "Left gastric artery",
    "Right gastric artery",
    "Left gastric vein",
    "Right gastric vein",
    "Pancreas",
    "Duodenal stump",
    "Duodenum",
    "Liver",
    "Gallbladder",
    "Falciform ligament",
    "Lesser omentum",
    "Stomach",
)


def _read_json(path: Path) -> dict[str, Any] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _clip_center(data: dict[str, Any], path: Path) -> float | None:
    clip = data.get("clip") or {}
    center = clip.get("center")
    if isinstance(center, (int, float)):
        return float(center)
    fps = data.get("fps")
    try:
        return int(path.stem) / float(fps)
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def _phase_names(data: dict[str, Any]) -> list[str]:
    names = []
    for phase in data.get("phases", []) or []:
        if isinstance(phase, dict) and isinstance(phase.get("phase_name"), str):
            name = phase["phase_name"].strip()
            if name and name not in names:
                names.append(name)
    return names


def _annotation(data: dict[str, Any]) -> dict[str, Any]:
    annotation = data.get("annotation")
    return annotation if isinstance(annotation, dict) else {}


def collect_dataset(dataset_root: str | Path) -> dict[str, Any]:
    root = Path(dataset_root).expanduser().resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Gastro28 dataset root not found: {root}")

    cases = []
    errors = []
    phase_clip_counts: Counter[str] = Counter()
    phase_case_sets: dict[str, set[str]] = defaultdict(set)
    phase_actions: dict[str, list[str]] = defaultdict(list)
    phase_appear: dict[str, Counter[str]] = defaultdict(Counter)
    all_appear: Counter[str] = Counter()
    phase_record_count = 0
    action_count = intent_count = tissue_state_count = 0
    clips_with_no_phase = clips_with_multiple_phases = 0
    frame_count_distribution: Counter[int] = Counter()
    visibility_checked: Counter[str] = Counter()
    visibility_text: Counter[str] = Counter()
    total_context_frames = 0

    case_dirs = sorted(
        (
            path
            for path in root.iterdir()
            if path.is_dir() and re.fullmatch(r"S\d+", path.name, re.I)
        ),
        key=lambda path: (int(re.sub(r"\D", "", path.name)), path.name),
    )

    for case_dir in case_dirs:
        context_dir = case_dir / "context"
        context_files = sorted(context_dir.glob("*.json")) if context_dir.is_dir() else []
        case_contexts = []
        case_phases: Counter[str] = Counter()
        case_action_count = case_intent_count = 0
        case_frame_count = 0
        for context_path in context_files:
            data = _read_json(context_path)
            if data is None:
                errors.append(f"{case_dir.name}/{context_path.relative_to(context_dir)}: invalid JSON object")
                continue
            annotation = _annotation(data)
            action = annotation.get("action")
            action = action.strip() if isinstance(action, str) else ""
            intent = annotation.get("intent")
            intent = intent.strip() if isinstance(intent, str) else ""
            tissue_state = annotation.get("tissue_state")
            tissue_state = tissue_state.strip() if isinstance(tissue_state, str) else ""
            phases = _phase_names(data)
            center = _clip_center(data, context_path)
            frame_dir = case_dir / "context_frames" / context_path.stem
            frame_paths = sorted(frame_dir.glob("*.jpg")) if frame_dir.is_dir() else []
            frame_count = len(frame_paths)
            frame_count_distribution[frame_count] += 1
            total_context_frames += frame_count
            case_frame_count += frame_count

            if action:
                action_count += 1
                case_action_count += 1
            if intent:
                intent_count += 1
                case_intent_count += 1
            tissue_state_count += bool(tissue_state)
            if not phases:
                clips_with_no_phase += 1
            if len(phases) > 1:
                clips_with_multiple_phases += 1
            for phase in phases:
                phase_clip_counts[phase] += 1
                phase_case_sets[phase].add(case_dir.name)
                case_phases[phase] += 1
                phase_record_count += 1
                if action:
                    phase_actions[phase].append(action)
                for appearance in data.get("appear", []) or []:
                    if isinstance(appearance, dict) and appearance.get("name"):
                        phase_appear[phase][str(appearance["name"])] += 1
            for appearance in data.get("appear", []) or []:
                if isinstance(appearance, dict) and appearance.get("name"):
                    all_appear[str(appearance["name"])] += 1
            visibility = annotation.get("visibility") or {}
            if isinstance(visibility, dict):
                for flag in ("smoke", "bleeding", "occlusion"):
                    detail = visibility.get(flag)
                    if isinstance(detail, dict):
                        if detail.get("checked") is True:
                            visibility_checked[flag] += 1
                        if isinstance(detail.get("text"), str) and detail["text"].strip():
                            visibility_text[flag] += 1

            case_contexts.append(
                {
                    "file": str(context_path.relative_to(root)),
                    "stem": context_path.stem,
                    "center_s": center,
                    "fps": data.get("fps"),
                    "video": data.get("video"),
                    "phases": phases,
                    "action_present": bool(action),
                    "intent_present": bool(intent),
                    "tissue_state_present": bool(tissue_state),
                    "appear": [
                        str(item["name"])
                        for item in data.get("appear", []) or []
                        if isinstance(item, dict) and item.get("name")
                    ],
                    "frame_count": frame_count,
                    "frame_dir": (
                        str(frame_dir.relative_to(root)) if frame_dir.is_dir() else None
                    ),
                    "frame_files": [
                        str(frame_path.relative_to(root)) for frame_path in frame_paths
                    ],
                    "frame_sample": (
                        str(frame_paths[0].relative_to(root)) if frame_paths else None
                    ),
                }
            )

        case_contexts.sort(
            key=lambda item: (
                item["center_s"] is None,
                item["center_s"] if item["center_s"] is not None else float("inf"),
                item["stem"],
            )
        )
        cases.append(
            {
                "case_id": case_dir.name,
                "context_count": len(context_files),
                "valid_context_count": len(case_contexts),
                "context_frame_count": case_frame_count,
                "action_count": case_action_count,
                "intent_count": case_intent_count,
                "phase_counts": dict(case_phases),
                "contexts": case_contexts,
            }
        )

    phase_summaries = []
    for phase in sorted(phase_clip_counts):
        texts = phase_actions[phase]
        action_theme_counts = Counter()
        anatomy_mention_counts = Counter()
        for text in texts:
            for term, pattern in ACTION_TERMS.items():
                if pattern.search(text):
                    action_theme_counts[term] += 1
            for term in ANATOMY_TERMS:
                if re.search(rf"\b{re.escape(term)}\b", text, re.I):
                    anatomy_mention_counts[term] += 1
        phase_summaries.append(
            {
                "phase": phase,
                "context_clips": phase_clip_counts[phase],
                "cases": len(phase_case_sets[phase]),
                "action_text_clips": len(texts),
                "action_themes": action_theme_counts.most_common(5),
                "anatomy_mentions": anatomy_mention_counts.most_common(5),
                "frequent_appeared_labels": phase_appear[phase].most_common(5),
            }
        )

    return {
        "dataset_root": str(root),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "case_count": len(case_dirs),
        "context_count": sum(case["context_count"] for case in cases),
        "valid_context_count": sum(case["valid_context_count"] for case in cases),
        "context_frame_count": total_context_frames,
        "frame_count_distribution": dict(sorted(frame_count_distribution.items())),
        "phase_record_count": phase_record_count,
        "action_annotation_count": action_count,
        "intent_annotation_count": intent_count,
        "tissue_state_annotation_count": tissue_state_count,
        "contexts_without_phase": clips_with_no_phase,
        "contexts_with_multiple_phases": clips_with_multiple_phases,
        "visibility_checked": dict(visibility_checked),
        "visibility_text_present": dict(visibility_text),
        "phase_summaries": phase_summaries,
        "appearance_labels": all_appear.most_common(),
        "cases": cases,
        "errors": errors,
    }


def _format_seconds(seconds: float | None) -> str:
    if seconds is None:
        return "n/a"
    total = max(0, int(seconds))
    return f"{total // 60:02d}:{total % 60:02d}"


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# Gastro28 sparse context annotation inventory",
        "",
        f"- Generated: `{summary['generated_at']}`",
        f"- Dataset root: `{summary['dataset_root']}`",
        f"- Cases scanned: **{summary['case_count']}**",
        f"- Context JSON clips: **{summary['valid_context_count']} / {summary['context_count']} valid**",
        f"- Context frames found under `context_frames/<clip>/`: **{summary['context_frame_count']}**",
        f"- Per-context frame counts: `{summary['frame_count_distribution']}`",
        f"- Clips with non-empty action annotation: **{summary['action_annotation_count']}**",
        f"- Clips with non-empty intent annotation: **{summary['intent_annotation_count']}**",
        f"- Clips with non-empty tissue-state annotation: **{summary['tissue_state_annotation_count']}**",
        f"- Phase records: **{summary['phase_record_count']}** "
        f"({summary['contexts_without_phase']} clips have no phase label; "
        f"{summary['contexts_with_multiple_phases']} have multiple phase labels)",
        "",
        "> **Interpretation boundary:** this is a sparse, descriptive inventory of the available Gastro28 context annotations. "
        "The labels describe selected recorded clips; they do not establish a complete procedure chronology, a clinical guideline, "
        "task completion, or an optimal action. The summary does not inspect or copy the images.",
        "",
        "## Collection method",
        "",
        "The collector scans every `S<number>/context/*.json`, reads the paired "
        "`S<number>/context_frames/<context-stem>/*.jpg` filenames, and records "
        "phase names, annotation-field coverage, clip-center time, and visible-label names. "
        "It keeps references relative to the dataset root rather than duplicating frame data; "
        "the optional JSON manifest lists every paired frame path. "
        "Case IDs are used as provided by the dataset.",
        "",
        "## Phase-level descriptive summary",
        "",
        "Counts below are annotated context clips carrying a phase label, not duration or prevalence in the full operation. "
        "Action-related verbs/device names and anatomy terms are simple text matches in annotation strings; they are not independently verified.",
        "",
        "| Phase label | Clips | Cases | Annotation text themes (clip count) | Anatomy mentions (clip count) |",
        "|---|---:|---:|---|---|",
    ]
    prominent = sorted(
        summary["phase_summaries"],
        key=lambda item: (-item["context_clips"], item["phase"]),
    )[:4]
    prominent_text = ", ".join(
        f"{item['phase']} ({item['context_clips']})" for item in prominent
    )
    for item in summary["phase_summaries"]:
        themes = ", ".join(f"{name} ({count})" for name, count in item["action_themes"]) or "—"
        anatomy = ", ".join(f"{name} ({count})" for name, count in item["anatomy_mentions"]) or "—"
        lines.append(
            f"| {item['phase']} | {item['context_clips']} | {item['cases']} | {themes} | {anatomy} |"
        )
    lines.extend(
        [
            "",
            f"**Coverage snapshot:** the most frequently tagged phases in this sparse set are {prominent_text}. "
            "This is a count of labeled context clips, not a measure of phase duration, frequency in a target population, "
            "or a recommended procedural order.",
            "",
        ]
    )

    lines.extend(
        [
            "",
            "### What the labels describe",
            "",
            "Across available action strings, the most frequently matched verbs and anatomy names are shown above. "
            "The table should be read as a summary of annotation wording only. It does not prescribe an order or say "
            "that one observed demonstration is correct.",
            "",
            "### Visibility fields",
            "",
            "| Field | Marked checked | Non-empty note |",
            "|---|---:|---:|",
        ]
    )
    for flag in ("smoke", "bleeding", "occlusion"):
        lines.append(
            f"| {flag} | {summary['visibility_checked'].get(flag, 0)} | "
            f"{summary['visibility_text_present'].get(flag, 0)} |"
        )

    lines.extend(
        [
            "",
            "## Per-case coverage",
            "",
            "`Phase counts` are counts of context clips carrying each phase label, ordered by descending count. "
            "`Example frame` points to the first available paired context frame and is not embedded in this report.",
            "",
            "| Case | Context clips | Context frames | Action notes | Intent notes | Phase counts | Example frame |",
            "|---|---:|---:|---:|---:|---|---|",
        ]
    )
    for case in summary["cases"]:
        phase_counts = ", ".join(
            f"{name}: {count}"
            for name, count in sorted(
                case["phase_counts"].items(), key=lambda item: (-item[1], item[0])
            )
        ) or "No phase labels"
        example = next(
            (
                context["frame_sample"]
                for context in case["contexts"]
                if context["frame_sample"]
            ),
            "—",
        )
        lines.append(
            f"| {case['case_id']} | {case['valid_context_count']} / {case['context_count']} | "
            f"{case['context_frame_count']} | {case['action_count']} | {case['intent_count']} | "
            f"{phase_counts} | `{example}` |"
        )

    lines.extend(
        [
            "",
            "## Case context index",
            "",
            "Each timestamp is `clip.center` in the source video's seconds when available. "
            "Phase labels are shown in the dataset order for that context; repeated clips are retained. "
            "This sparse index is not a continuous phase timeline.",
            "",
        ]
    )
    for case in summary["cases"]:
        lines.extend([f"### {case['case_id']}", ""])
        if not case["contexts"]:
            lines.extend(["No valid context JSON records found.", ""])
            continue
        lines.extend(
            [
                "| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |",
                "|---:|---|---|---:|---:|---:|---:|---|",
            ]
        )
        for context in case["contexts"]:
            phase = ", ".join(context["phases"]) or "—"
            lines.append(
                f"| {_format_seconds(context['center_s'])} | `{context['file']}` | {phase} | "
                f"{'yes' if context['action_present'] else 'no'} | "
                f"{'yes' if context['intent_present'] else 'no'} | "
                f"{'yes' if context['tissue_state_present'] else 'no'} | {context['frame_count']} | "
                f"`{context['frame_dir'] or 'missing'}` |"
            )
        lines.append("")

    if summary["errors"]:
        lines.extend(["## Collection warnings", ""])
        lines.extend(f"- {warning}" for warning in summary["errors"])
        lines.append("")
    lines.extend(
        [
            "## Re-run",
            "",
            "```bash",
            "conda activate vlm",
            "python scripts/summarize_gastro28.py "
            f'"{summary["dataset_root"]}" '
            "--output docs/gastro28_annotation_summary.md",
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "dataset_root",
        nargs="?",
        type=Path,
        default=Path("/run/media/yuxuanzhang/yuxuazha/Datasets/Gastro28"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("docs/gastro28_annotation_summary.md"),
    )
    parser.add_argument("--json-output", type=Path)
    args = parser.parse_args(argv)
    summary = collect_dataset(args.dataset_root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_markdown(summary), encoding="utf-8")
    if args.json_output:
        args.json_output.parent.mkdir(parents=True, exist_ok=True)
        args.json_output.write_text(
            json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    print(
        f"Wrote {args.output}: {summary['case_count']} cases, "
        f"{summary['valid_context_count']} context records, "
        f"{summary['context_frame_count']} context frames."
    )
