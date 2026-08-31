from __future__ import annotations

import hashlib
from typing import Any

from langchain_text_splitters import RecursiveCharacterTextSplitter


class ContractChunker:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 150):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " "],
            length_function=len,
        )

    def chunk_pages(self, pages: list[dict[str, Any]], contract_id: str) -> list[dict[str, Any]]:
        chunks: list[dict[str, Any]] = []
        for page in pages:
            text = page.get("text", "")
            if not text:
                continue
            page_chunks = self.splitter.split_text(text)
            for index, chunk_text in enumerate(page_chunks, start=1):
                chunk_id = f"{contract_id}_chunk_{len(chunks) + 1:03d}"
                source = page.get("source", "unknown")
                section = self._detect_section(chunk_text)
                chunks.append({
                    "chunk_id": chunk_id,
                    "contract_id": contract_id,
                    "page": page.get("page", 1),
                    "source_file": source,
                    "section": section,
                    "text": chunk_text,
                    "original_text": chunk_text,
                    "hash": hashlib.sha256(chunk_text.encode("utf-8")).hexdigest(),
                })
        return chunks

    @staticmethod
    def _detect_section(text: str) -> str | None:
        text_upper = text.upper()
        markers = [
            "TERMINATION", "PAYMENT", "CONFIDENTIALITY", "LIABILITY",
            "INDEMNITY", "INTELLECTUAL PROPERTY", "GOVERNING LAW",
            "DATA PRIVACY", "RENEWAL", "WARRANTY", "NON-COMPETE",
            "NON-SOLICITATION", "FORCE MAJEURE", "INSURANCE",
            "SERVICE LEVEL", "AUDIT", "COMPLIANCE", "ASSIGNMENT",
        ]
        for marker in markers:
            if marker in text_upper:
                return marker.title()
        return None
