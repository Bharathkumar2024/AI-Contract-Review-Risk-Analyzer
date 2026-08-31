from __future__ import annotations

import re
import unicodedata
from typing import Any


def normalize_whitespace(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"\u00a0", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    return text.strip()


def clean_text(raw_text: str) -> dict[str, Any]:
    """Normalize the extracted text while preserving legal wording."""
    cleaned = normalize_whitespace(raw_text)
    cleaned = re.sub(r"\n\s*\n\s*\n+", "\n\n", cleaned)
    cleaned = re.sub(r"\s+([,.;:!?])", r"\1", cleaned)
    cleaned = cleaned.replace("\ufeff", "")
    cleaned = cleaned.strip()
    return {
        "cleaned_text": cleaned,
        "original_text": raw_text,
        "artifact_removed": raw_text != cleaned,
    }


def build_page_text(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for page in pages:
        cleaned = clean_text(page.get("text", ""))
        result.append({
            "page": page.get("page", 1),
            "text": cleaned["cleaned_text"],
            "original_text": cleaned["original_text"],
            "source": page.get("source", "unknown"),
        })
    return result
