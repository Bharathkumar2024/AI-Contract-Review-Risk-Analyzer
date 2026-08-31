from __future__ import annotations

import re
from typing import Any


class ObligationExtractor:
    @staticmethod
    def extract_obligations(chunks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        obligations: list[dict[str, Any]] = []
        for chunk in chunks:
            text = chunk.get("text", "")
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            for line in lines:
                lower = line.lower()
                if any(term in lower for term in ["shall", "must", "will", "agrees to"]):
                    obligations.append({
                        "party": "Party identified in text",
                        "obligation": line[:200],
                        "deadline": "Not specified in the contract.",
                        "frequency": "Not specified in the contract.",
                        "consequence": "Not specified in the contract.",
                        "source": chunk.get("source_file", "Unknown"),
                        "page": chunk.get("page", 0),
                        "source_text": line,
                    })
        return obligations[:10]
