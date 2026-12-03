# Dataset-derived observations

Records in this directory include both aggregate summaries and clip-level
verbatim annotations from the local Gastro28 copy. Clip-level records preserve
the annotation's action, intent, tissue-state, free-text, and relevant
visibility fields together with phase and clip references. They are
intentionally stored separately from guideline knowledge and case experience,
and can only be retrieved by explicitly asking for `dataset_observation`
evidence.

These records do **not** establish a complete operation chronology, clinical
workflow, correct technique, task completion, recommended action, or
patient-specific advice. Counts describe selected annotated clips; simple
keyword matches in annotation text are not independently validated against
video. The local JSON does not identify annotation authors or establish that
the text is a spoken transcript. The dataset release, citation, and terms for
this local copy still need confirmation.

Detailed per-clip records are generated locally under
`gastro28/clips/`. That directory is git-ignored pending confirmation of the
dataset's citation and redistribution terms; it is still loaded by the local
retriever when present.

Regenerate aggregate phase records without copying images or case-level paths:

```bash
python scripts/build_gastro28_knowledge.py "/path/to/Gastro28"
```

Existing records are skipped by default to avoid overwriting manual edits. Use
`--force` only when intentionally regenerating them.
