from __future__ import annotations

import re
from typing import Any

from src.config import CLAUSE_TYPES


class ClauseClassifier:
    @staticmethod
    def classify_chunk(chunk_text: str, page: int = 0) -> dict[str, Any]:
        text = chunk_text.lower()
        matched = []
        for clause in CLAUSE_TYPES:
            if clause.lower() in text or ClauseClassifier._keyword_alias(clause, text):
                matched.append(clause)
        clause_type = matched[0] if matched else "Other"
        confidence = 0.6 if matched else 0.3
        explanation = "The excerpt discusses a contractual term that may affect the relationship between the parties."
        if "payment" in text:
            explanation = "This clause appears to address fees, invoicing, timing, or payment obligations."
        elif "termination" in text:
            explanation = "This clause appears to address the circumstances and procedure for ending the agreement."
        elif "confidential" in text or "non-disclosure" in text:
            explanation = "This clause appears to define confidentiality obligations and information handling requirements."
        elif "liability" in text:
            explanation = "This clause appears to set out risk allocation and potential exposure for losses or damages."
        elif "governing law" in text or "jurisdiction" in text:
            explanation = "This clause appears to specify the legal framework and forum for disputes."
        elif "indemn" in text:
            explanation = "This clause appears to require one party to protect another from specified losses or claims."
        elif "renewal" in text:
            explanation = "This clause appears to address continuation or extension of the agreement."
        elif "privacy" in text or "personal data" in text:
            explanation = "This clause appears to address data handling and privacy obligations."
        elif "intellectual property" in text or "ip" in text:
            explanation = "This clause appears to address ownership, licensing, or protection of intellectual property."
        return {
            "clause_type": clause_type,
            "type": clause_type,
            "confidence": round(confidence, 2),
            "summary": explanation,
            "explanation": explanation,
            "plain_language_explanation": explanation,
            "page": page,
            "source": chunk_text,
            "source_text": chunk_text,
        }

    @staticmethod
    def _keyword_alias(clause: str, text: str) -> bool:
        aliases = {
            "Payment": ["fees", "invoice", "payable", "payment"],
            "Confidentiality": ["confidential", "non-disclosure", "nda"],
            "Termination": ["terminate", "termination"],
            "Liability": ["liability", "damages"],
            "Indemnity": ["indemnify", "indemnity"],
            "Intellectual Property": ["intellectual property", "ip rights", "copyright", "patent", "trademark"],
            "Data Privacy": ["personal data", "privacy", "data protection"],
            "Data Protection": ["data protection", "security incident"],
            "Governing Law": ["governing law", "jurisdiction"],
            "Dispute Resolution": ["arbitration", "dispute", "mediation"],
            "Warranty": ["warranty", "warranties"],
            "Renewal": ["renewal", "auto-renew"],
            "Non-Compete": ["non-compete", "non compete"],
            "Non-Solicitation": ["non-solicitation", "non solicitation"],
            "Force Majeure": ["force majeure"],
            "Insurance": ["insurance"],
            "Security": ["security", "cyber"],
            "Delivery": ["delivery", "shipment"],
            "Service Level Agreement": ["service levels", "sla"],
            "Audit": ["audit"],
            "Compliance": ["compliance", "regulatory"],
            "Assignment": ["assignment"],
            "Confidential Information": ["confidential information"],
        }
        for alias in aliases.get(clause, []):
            if alias in text:
                return True
        return False
