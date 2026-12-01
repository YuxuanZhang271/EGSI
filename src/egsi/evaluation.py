"""Retrieval benchmark runner for an expert-reviewed JSONL query set."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from .rag import HybridRetriever


def load_queries(path: str | Path) -> list[dict[str, Any]]:
    rows = []
    with Path(path).open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            if not isinstance(row, dict) or not isinstance(row.get("query"), str):
                raise ValueError(f"query row {line_number} needs a string query")
            relevant = row.get("relevant_ids")
            if not isinstance(relevant, list) or not relevant:
                raise ValueError(
                    f"query row {line_number} needs non-empty relevant_ids"
                )
            rows.append(row)
    return rows


def evaluate_retrieval(
    retriever: HybridRetriever,
    queries: list[dict[str, Any]],
    *,
    top_k: int = 5,
    dense: bool = False,
) -> dict[str, Any]:
    if not queries:
        raise ValueError("the retrieval benchmark has no queries")
    if any(not item.get("relevant_ids") for item in queries):
        raise ValueError("every retrieval benchmark query needs relevant_ids")
    recall_values, reciprocal_ranks, ndcg_values = [], [], []
    for item in queries:
        document_type = item.get("document_type", "guideline")
        hits = retriever.retrieve(
            item["query"],
            document_type=document_type,
            procedure=item.get("procedure", "laparoscopic_gastrectomy"),
            stage_id=item.get("stage_id"),
            top_k=top_k,
            dense=dense,
        )
        relevant = set(str(value) for value in item["relevant_ids"])
        ranked = [hit.evidence_id for hit in hits]
        found = [identifier for identifier in ranked if identifier in relevant]
        recall_values.append(len(set(found)) / len(relevant) if relevant else 1.0)
        reciprocal_ranks.append(
            1 / (ranked.index(found[0]) + 1) if found else 0.0
        )
        dcg = sum(
            1 / math.log2(rank + 1)
            for rank, identifier in enumerate(ranked, start=1)
            if identifier in relevant
        )
        ideal = sum(
            1 / math.log2(rank + 1)
            for rank in range(1, min(len(relevant), top_k) + 1)
        )
        ndcg_values.append(dcg / ideal if ideal else 1.0)
    return {
        "queries": len(queries),
        "top_k": top_k,
        "dense": dense,
        "recall_at_k": sum(recall_values) / len(recall_values),
        "mrr": sum(reciprocal_ranks) / len(reciprocal_ranks),
        "ndcg_at_k": sum(ndcg_values) / len(ndcg_values),
    }
