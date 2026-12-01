#!/usr/bin/env python3
"""Evaluate lexical or dense/hybrid retrieval on an expert-labeled JSONL set."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from egsi.evaluation import evaluate_retrieval, load_queries
from egsi.rag import HybridRetriever


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queries", type=Path)
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--dense", action="store_true")
    parser.add_argument("--knowledge", type=Path, default=ROOT / "knowledge")
    parser.add_argument("--qdrant", type=Path, default=ROOT / "data" / "qdrant")
    args = parser.parse_args()
    result = evaluate_retrieval(
        HybridRetriever(args.knowledge, qdrant_path=args.qdrant),
        load_queries(args.queries),
        top_k=args.top_k,
        dense=args.dense,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
