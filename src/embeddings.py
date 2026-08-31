from __future__ import annotations

from functools import lru_cache
from typing import Any

from sentence_transformers import SentenceTransformer

from src.config import DEFAULT_EMBEDDING_MODEL


@lru_cache(maxsize=1)
def get_embedding_model(model_name: str = DEFAULT_EMBEDDING_MODEL) -> SentenceTransformer:
    """Load and cache the embedding model."""
    return SentenceTransformer(model_name)


def embed_texts(texts: list[str], model_name: str = DEFAULT_EMBEDDING_MODEL) -> list[list[float]]:
    """Create embeddings for a list of texts."""
    model = get_embedding_model(model_name)
    return model.encode(texts, convert_to_numpy=True, show_progress_bar=False).tolist()


def embed_query(query: str, model_name: str = DEFAULT_EMBEDDING_MODEL) -> list[float]:
    """Embed a single query."""
    model = get_embedding_model(model_name)
    result = model.encode([query], convert_to_numpy=True, show_progress_bar=False)
    return result[0].tolist()
