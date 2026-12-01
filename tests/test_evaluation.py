from egsi.evaluation import evaluate_retrieval
from egsi.rag import HybridRetriever


def test_retrieval_metrics_are_computed(tmp_path):
    retriever = HybridRetriever(tmp_path)
    queries = [
        {
            "query": "hepatic artery visibility",
            "relevant_ids": ["no-document"],
            "document_type": "guideline",
        }
    ]

    metrics = evaluate_retrieval(retriever, queries, top_k=5)

    assert metrics["queries"] == 1
    assert metrics["recall_at_k"] == 0
    assert metrics["mrr"] == 0
