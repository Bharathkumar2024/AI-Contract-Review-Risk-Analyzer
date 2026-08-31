from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import faiss
import numpy as np

from src.config import VECTOR_STORE_DIR
from src.logger import log_error, log_info


class FAISSVectorStore:
    def __init__(self, index_path: str | os.PathLike[str] | None = None):
        self.index_path = Path(index_path) if index_path else VECTOR_STORE_DIR
        self.index_path.mkdir(parents=True, exist_ok=True)
        self.index: faiss.Index | None = None
        self.metadata: list[dict[str, Any]] = []
        self.dimension = 384

    def create_index(self, dimension: int | None = None) -> faiss.Index:
        dim = dimension or self.dimension
        self.index = faiss.IndexFlatL2(dim)
        return self.index

    def add_chunks(self, vectors: list[list[float]], metadata: list[dict[str, Any]]) -> None:
        if not vectors:
            return
        if len(vectors) != len(metadata):
            raise ValueError("Vector and metadata counts must match.")
        if self.index is None:
            self.create_index(len(vectors[0]))
        matrix = np.asarray(vectors, dtype="float32")
        if matrix.ndim != 2 or matrix.shape[1] != self.index.d:
            raise ValueError("Embedding dimensions do not match the FAISS index.")
        self.index.add(matrix)
        self.metadata.extend(metadata)

    def save_index(self, contract_id: str) -> str:
        if self.index is None:
            raise ValueError("No FAISS index has been created.")
        contract_dir = self.index_path / contract_id
        contract_dir.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(contract_dir / "index.faiss"))
        metadata_path = contract_dir / "metadata.json"
        import json
        with metadata_path.open("w", encoding="utf-8") as fh:
            json.dump(self.metadata, fh, ensure_ascii=False, indent=2)
        log_info(f"Saved FAISS index for contract {contract_id}")
        return str(contract_dir)

    def load_index(self, contract_id: str) -> tuple[faiss.Index, list[dict[str, Any]]]:
        contract_dir = self.index_path / contract_id
        index_file = contract_dir / "index.faiss"
        metadata_file = contract_dir / "metadata.json"
        if not index_file.exists() or not metadata_file.exists():
            raise FileNotFoundError(f"No stored vector index found for contract {contract_id}")

        index = faiss.read_index(str(index_file))
        import json
        with metadata_file.open("r", encoding="utf-8") as fh:
            metadata = json.load(fh)
        if not isinstance(metadata, list) or len(metadata) != index.ntotal:
            raise ValueError("FAISS metadata does not match the stored index.")
        self.index = index
        self.metadata = metadata
        log_info(f"Loaded FAISS index for contract {contract_id}")
        return index, metadata

    def search(self, query_vector: list[float], k: int = 5) -> list[dict[str, Any]]:
        if self.index is None:
            raise ValueError("No FAISS index has been created.")
        query = np.asarray([query_vector], dtype="float32")
        if query.shape[1] != self.index.d:
            raise ValueError("Query embedding dimensions do not match the FAISS index.")
        result_count = min(max(1, k), self.index.ntotal)
        distances, indices = self.index.search(query, result_count)
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < 0 or idx >= len(self.metadata):
                continue
            metadata = dict(self.metadata[int(idx)])
            metadata.setdefault("source", metadata.get("source_file", "Unknown"))
            metadata["distance"] = float(distance)
            metadata["score"] = float(max(0.0, 1.0 / (1.0 + distance)))
            results.append(metadata)
        return results
