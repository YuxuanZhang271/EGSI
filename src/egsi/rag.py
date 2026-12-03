"""Separate clinical, case-experience, and dataset-observation retrieval."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal
from uuid import NAMESPACE_URL, uuid5

import yaml

from .models import RetrievedEvidence

DOCUMENT_TYPE = Literal["guideline", "experience", "dataset_observation"]
DOCUMENT_TYPES = ("guideline", "experience", "dataset_observation")
TOKEN_RE = re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*", re.IGNORECASE)


@dataclass
class KnowledgeDocument:
    id: str
    title: str
    text: str
    procedure: str
    document_type: DOCUMENT_TYPE
    stage_id: str | None
    source: dict[str, Any]
    metadata: dict[str, Any]
    path: str

    @property
    def review_status(self) -> str:
        if self.source.get("expert_reviewed") is True:
            return "reviewed"
        if self.source.get("expert_reviewed") is False:
            return "pending_review"
        return "unreviewed"

    def as_evidence(self, score: float) -> RetrievedEvidence:
        return RetrievedEvidence(
            evidence_id=self.id,
            document_type=self.document_type,
            text=self.text,
            source={**self.source, "path": self.path},
            score=score,
            review_status=self.review_status,
            metadata={
                **self.metadata,
                "title": self.title,
                "procedure": self.procedure,
                "stage_id": self.stage_id,
            },
        )


def _tokens(text: str) -> list[str]:
    return [match.group(0).casefold() for match in TOKEN_RE.finditer(text)]


def _yaml_text(data: dict[str, Any]) -> str:
    parts = [
        str(data.get("title", "")),
        str(data.get("objective", "")),
        str(data.get("text", "")),
    ]
    for key in (
        "anatomical_landmarks",
        "prerequisites",
        "expected_observations",
        "completion_criteria",
        "safety_constraints",
        "cautions",
        "candidate_tasks",
    ):
        value = data.get(key, [])
        if isinstance(value, list):
            parts.extend(str(item) for item in value)
        elif value:
            parts.append(str(value))
    return "\n".join(part for part in parts if part.strip())


def load_documents(knowledge_root: str | Path) -> list[KnowledgeDocument]:
    root = Path(knowledge_root)
    documents: list[KnowledgeDocument] = []
    for path in sorted(root.rglob("*.yaml")) + sorted(root.rglob("*.yml")):
        try:
            raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            continue
        if not isinstance(raw, dict) or not raw.get("id"):
            continue
        source = raw.get("source") if isinstance(raw.get("source"), dict) else {}
        document_type = raw.get("document_type")
        if document_type is not None and document_type not in DOCUMENT_TYPES:
            continue
        if document_type is None:
            # Directory determines data kind, not whether it is trusted.
            relative = path.relative_to(root).parts
            if "experience" in relative:
                document_type = "experience"
            elif "dataset_observations" in relative:
                document_type = "dataset_observation"
            else:
                document_type = "guideline"
        text = _yaml_text(raw).strip()
        if not text:
            continue
        metadata = raw.get("metadata")
        metadata = dict(metadata) if isinstance(metadata, dict) else {}
        metadata.update(
            {
                key: raw[key]
                for key in ("version", "step_id", "anatomy", "tags")
                if key in raw and key not in metadata
            }
        )
        documents.append(
            KnowledgeDocument(
                id=str(raw["id"]),
                title=str(raw.get("title", raw["id"])),
                text=text,
                procedure=str(raw.get("procedure", "laparoscopic_gastrectomy")),
                document_type=document_type,
                stage_id=str(raw["stage_id"]) if raw.get("stage_id") else None,
                source=source,
                metadata=metadata,
                path=str(path),
            )
        )
    return documents


def bm25_scores(query: str, documents: list[KnowledgeDocument]) -> list[tuple[int, float]]:
    """Small BM25 implementation suitable for inspectable, local pilot corpora."""
    query_tokens = _tokens(query)
    if not query_tokens or not documents:
        return []
    tokenized = [_tokens(f"{doc.title}\n{doc.text}") for doc in documents]
    lengths = [len(tokens) for tokens in tokenized]
    average_length = sum(lengths) / len(lengths) or 1.0
    doc_freq: Counter[str] = Counter()
    term_freqs: list[Counter[str]] = []
    for tokens in tokenized:
        counts = Counter(tokens)
        term_freqs.append(counts)
        doc_freq.update(counts.keys())
    k1, b = 1.5, 0.75
    scored = []
    for index, counts in enumerate(term_freqs):
        score = 0.0
        for token in query_tokens:
            frequency = counts.get(token, 0)
            if not frequency:
                continue
            inverse = math.log(
                1.0
                + (len(documents) - doc_freq[token] + 0.5)
                / (doc_freq[token] + 0.5)
            )
            denominator = frequency + k1 * (
                1 - b + b * lengths[index] / average_length
            )
            score += inverse * (frequency * (k1 + 1)) / denominator
        if score > 0:
            scored.append((index, score))
    return sorted(scored, key=lambda item: item[1], reverse=True)


class HybridRetriever:
    """Lexical BM25 works without model downloads; dense RAG is an optional upgrade."""

    def __init__(
        self,
        knowledge_root: str | Path,
        *,
        qdrant_path: str | Path = "data/qdrant",
        embedding_model: str = "Qwen/Qwen3-Embedding-0.6B",
    ):
        self.knowledge_root = Path(knowledge_root)
        self.qdrant_path = Path(qdrant_path)
        self.embedding_model_name = embedding_model
        self._embedder = None
        self._client = None

    def _load_embedder(self):
        if self._embedder is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as error:
                raise RuntimeError(
                    "Dense retrieval needs the optional rag dependencies. "
                    'Install with: pip install -e ".[rag]"'
                ) from error
            self._embedder = SentenceTransformer(
                self.embedding_model_name, device="cpu"
            )
        return self._embedder

    def _load_qdrant(self):
        if self._client is None:
            try:
                from qdrant_client import QdrantClient
            except ImportError as error:
                raise RuntimeError(
                    "Dense retrieval needs qdrant-client. "
                    'Install with: pip install -e ".[rag]"'
                ) from error
            self.qdrant_path.parent.mkdir(parents=True, exist_ok=True)
            self._client = QdrantClient(path=str(self.qdrant_path))
        return self._client

    @staticmethod
    def _collection(document_type: DOCUMENT_TYPE) -> str:
        collection_names = {
            "guideline": "egsi_guidelines",
            "experience": "egsi_experiences",
            "dataset_observation": "egsi_dataset_observations",
        }
        return collection_names[document_type]

    @staticmethod
    def _eligible(
        documents: list[KnowledgeDocument],
        document_type: DOCUMENT_TYPE,
        procedure: str | None,
        stage_id: str | None,
    ) -> list[KnowledgeDocument]:
        return [
            document
            for document in documents
            if document.document_type == document_type
            and (document_type != "guideline" or document.source.get("expert_reviewed") is True)
            and (procedure is None or document.procedure == procedure)
            and (
                stage_id is None
                or document.stage_id == stage_id
                or (
                    document.stage_id is None
                    and (
                        not document.metadata.get("stage_ids")
                        or stage_id in document.metadata.get("stage_ids", [])
                    )
                )
            )
        ]

    def index_dense(
        self, document_type: DOCUMENT_TYPE = "guideline"
    ) -> int:
        """Index one store. Unreviewed guideline records are always excluded."""
        documents = self._eligible(
            load_documents(self.knowledge_root), document_type, None, None
        )
        if not documents:
            return 0
        try:
            from qdrant_client import models
        except ImportError as error:
            raise RuntimeError(
                'Dense indexing needs qdrant-client. Install with: pip install -e ".[rag]"'
            ) from error
        embedder = self._load_embedder()
        client = self._load_qdrant()
        collection = self._collection(document_type)
        dimension = embedder.get_sentence_embedding_dimension()
        if not client.collection_exists(collection):
            client.create_collection(
                collection_name=collection,
                vectors_config=models.VectorParams(
                    size=dimension, distance=models.Distance.COSINE
                ),
            )
        else:
            existing = client.get_collection(collection)
            configured_size = (
                existing.config.params.vectors.size
                if hasattr(existing.config.params.vectors, "size")
                else None
            )
            if configured_size is not None and configured_size != dimension:
                raise RuntimeError(
                    f"Existing {collection} collection has vector size "
                    f"{configured_size}, expected {dimension}. Choose another "
                    "Qdrant path or migrate that local index explicitly."
                )
        embeddings = embedder.encode(
            [f"{doc.title}\n{doc.text}" for doc in documents],
            normalize_embeddings=True,
            show_progress_bar=True,
        )
        points = []
        for document, vector in zip(documents, embeddings):
            payload = {
                "id": document.id,
                "title": document.title,
                "text": document.text,
                "procedure": document.procedure,
                "stage_id": document.stage_id or "",
                "document_type": document.document_type,
                "source": document.source,
                "metadata": document.metadata,
                "path": document.path,
                "review_status": document.review_status,
            }
            points.append(
                models.PointStruct(
                    id=str(uuid5(NAMESPACE_URL, document.id)),
                    vector=vector.tolist(),
                    payload=payload,
                )
            )
        client.upsert(collection_name=collection, points=points)
        return len(points)

    def retrieve(
        self,
        query: str,
        *,
        document_type: DOCUMENT_TYPE = "guideline",
        procedure: str | None = "laparoscopic_gastrectomy",
        stage_id: str | None = None,
        top_k: int = 5,
        dense: bool = False,
        rrf_k: int = 60,
    ) -> list[RetrievedEvidence]:
        if not 1 <= top_k <= 50:
            raise ValueError("top_k must be between 1 and 50")
        all_documents = load_documents(self.knowledge_root)
        documents = self._eligible(all_documents, document_type, procedure, stage_id)
        lexical = bm25_scores(query, documents)
        lexical_ranks = {index: rank for rank, (index, _) in enumerate(lexical, 1)}
        lexical_scores = dict(lexical)
        dense_ranks: dict[str, int] = {}
        dense_payloads: dict[str, dict[str, Any]] = {}

        if dense and documents:
            embedder = self._load_embedder()
            client = self._load_qdrant()
            collection = self._collection(document_type)
            if client.collection_exists(collection):
                vector = embedder.encode(query, normalize_embeddings=True).tolist()
                result = client.query_points(
                    collection_name=collection,
                    query=vector,
                    limit=min(100, max(top_k * 5, 20)),
                    with_payload=True,
                )
                allowed_ids = {doc.id for doc in documents}
                for rank, point in enumerate(result.points, 1):
                    payload = point.payload or {}
                    identifier = str(payload.get("id", ""))
                    if identifier in allowed_ids:
                        dense_ranks[identifier] = rank
                        dense_payloads[identifier] = payload

        fused = []
        for index, document in enumerate(documents):
            rank = lexical_ranks.get(index)
            dense_rank = dense_ranks.get(document.id)
            if rank is None and dense_rank is None:
                continue
            score = (1 / (rrf_k + rank) if rank else 0.0) + (
                1 / (rrf_k + dense_rank) if dense_rank else 0.0
            )
            if not dense:
                score += lexical_scores.get(index, 0.0) * 1e-3
            fused.append((document, score))
        fused.sort(key=lambda item: item[1], reverse=True)
        return [document.as_evidence(score) for document, score in fused[:top_k]]
