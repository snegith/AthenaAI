from pathlib import Path
from typing import Any

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import get_settings


class VectorStore:
    """ChromaDB wrapper for cross-session study summaries."""

    def __init__(self) -> None:
        settings = get_settings()
        chroma_path = Path(settings.chroma_path)
        chroma_path.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(
            path=str(chroma_path),
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name="session_summaries",
            metadata={"hnsw:space": "cosine"},
        )

    def store_session_summary(
        self,
        session_id: str,
        learner_id: str,
        summary: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        meta = {
            "session_id": session_id,
            "learner_id": learner_id,
            **(metadata or {}),
        }
        self._collection.upsert(
            ids=[session_id],
            documents=[summary],
            metadatas=[meta],
        )

    def get_recent_summaries(
        self, learner_id: str, limit: int = 5
    ) -> list[dict[str, Any]]:
        results = self._collection.get(
            where={"learner_id": learner_id},
            include=["documents", "metadatas"],
        )
        summaries: list[dict[str, Any]] = []
        if results and results.get("documents"):
            for doc, meta in zip(results["documents"], results["metadatas"] or []):
                summaries.append({"summary": doc, "metadata": meta or {}})
        return summaries[-limit:]

    def search_summaries(
        self, learner_id: str, query: str, limit: int = 3
    ) -> list[dict[str, Any]]:
        results = self._collection.query(
            query_texts=[query],
            n_results=limit,
            where={"learner_id": learner_id},
            include=["documents", "metadatas", "distances"],
        )
        summaries: list[dict[str, Any]] = []
        if results and results.get("documents"):
            docs = results["documents"][0]
            metas = results["metadatas"][0] if results.get("metadatas") else []
            distances = results["distances"][0] if results.get("distances") else []
            for doc, meta, dist in zip(docs, metas, distances):
                summaries.append(
                    {"summary": doc, "metadata": meta or {}, "distance": dist}
                )
        return summaries


_vector_store: VectorStore | None = None


def reset_vector_store() -> None:
    global _vector_store
    _vector_store = None


def get_vector_store() -> VectorStore:
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store
