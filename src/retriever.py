from __future__ import annotations

from typing import Any

from src.embeddings import embed_query
from src.config import DEFAULT_EMBEDDING_MODEL, TOP_K_RESULTS
from src.vector_store import FAISSVectorStore


class ContractRetriever:
    def __init__(self, store: FAISSVectorStore):
        self.store = store

    def search(self, question: str, k: int = TOP_K_RESULTS) -> list[dict[str, Any]]:
        query_vector = embed_query(question, DEFAULT_EMBEDDING_MODEL)
        return self.store.search(query_vector, k=k)
