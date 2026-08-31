from __future__ import annotations

import re
from typing import Any


NOT_SPECIFIED = "Not specified in the contract."


class ContractSummarizer:
    def summarize(self, pages: list[dict[str, Any]], contract_type: str | None = None) -> dict[str, Any]:
        text = "\n".join(page.get("text", "") for page in pages)
        effective_date = self._extract_date(text, ["effective date", "effective", "commencement date", "this agreement is effective"])
        expiration_date = self._extract_date(text, ["expiration date", "expires on", "term expires"])
        parties = self._extract_parties(text)
        clauses = self._extract_clause_names(text)
        obligations = self._extract_main_obligations(text)
        risks = self._extract_risks(text)

        summary = {
            "Contract Type": contract_type or self._infer_contract_type(text),
            "Parties": parties,
            "Effective Date": effective_date or NOT_SPECIFIED,
            "Expiration Date": expiration_date or NOT_SPECIFIED,
            "Renewal Terms": self._extract_renewal_terms(text),
            "Payment Terms": self._extract_payment_terms(text),
            "Termination Terms": self._extract_termination_terms(text),
            "Governing Law": self._extract_governing_law(text),
            "Main Obligations": obligations,
            "Major Risks": risks,
            "Executive Summary": self._build_executive_summary(parties, text),
            "Plain-Language Summary": self._build_plain_language_summary(parties, text),
        }
        return summary

    @staticmethod
    def _infer_contract_type(text: str) -> str:
        lower = text.lower()
        if "service" in lower and "provider" in lower:
            return "Service Agreement"
        if "software" in lower or "license" in lower:
            return "Software License Agreement"
        if "employment" in lower or "employee" in lower:
            return "Employment Agreement"
        if "master" in lower and "agreement" in lower:
            return "Master Services Agreement"
        return "Commercial Agreement"

    @staticmethod
    def _extract_parties(text: str) -> str:
        between_match = re.search(
            r"between\s+(.+?)\s+\(\s*['\"]?Party\s+A['\"]?\s*\)\s+and\s+(.+?)\s+\(\s*['\"]?Party\s+B['\"]?\s*\)",
            text,
            re.IGNORECASE,
        )
        if between_match:
            return f"{between_match.group(1).strip()} and {between_match.group(2).strip()}"
        if "provider" in text.lower() and "customer" in text.lower():
            return "Provider and Customer"
        return NOT_SPECIFIED

    @staticmethod
    def _extract_date(text: str, labels: list[str]) -> str | None:
        for label in labels:
            pattern = re.compile(rf"{label}(?:\s+as of)?[\s:]+([A-Za-z]+ \d{{1,2}}, \d{{4}}|\d{{1,2}}/[\d/]+/\d{{4}}|\d{{4}}-\d{{2}}-\d{{2}})", re.IGNORECASE)
            match = pattern.search(text)
            if match:
                return match.group(1)
        return None

    @staticmethod
    def _extract_clause_names(text: str) -> list[str]:
        names = []
        clauses = ["termination", "payment", "confidentiality", "liability", "indemnity", "renewal", "governing law", "data privacy", "ip"]
        for clause in clauses:
            if clause in text.lower():
                names.append(clause.title())
        return names or ["General business terms"]

    @staticmethod
    def _extract_main_obligations(text: str) -> list[str]:
        obligations = []
        patterns = [
            r"shall\s+deliver\s+[^\n.]+",
            r"shall\s+pay\s+[^\n.]+",
            r"must\s+maintain\s+[^\n.]+",
            r"shall\s+protect\s+[^\n.]+",
            r"shall\s+provide\s+[^\n.]+",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                obligations.append(match.group(0))
        return obligations[:5] or ["Not clearly identified in extracted text."]

    @staticmethod
    def _extract_risks(text: str) -> list[str]:
        risks = []
        phrases = [
            "unlimited liability",
            "indemnify",
            "confidential information",
            "data breach",
            "termination without cause",
            "automatic renewal",
            "non-compete",
            "liquidated damages",
            "exclusive rights",
        ]
        for phrase in phrases:
            if phrase in text.lower():
                risks.append(phrase.title())
        return risks[:5] or ["No obvious high-risk term detected in the extracted text."]

    @staticmethod
    def _extract_renewal_terms(text: str) -> str:
        if any(term in text.lower() for term in ["automatic renewal", "renew automatically", "auto-renew"]):
            return "Automatic renewal may apply; review the renewal clause carefully."
        if "renewal" in text.lower():
            return "Renewal terms are mentioned in the contract."
        return NOT_SPECIFIED

    @staticmethod
    def _extract_payment_terms(text: str) -> str:
        if "monthly" in text.lower() or "annual" in text.lower():
            return "Payment terms are described within the contract text."
        if "fee" in text.lower() or "payment" in text.lower():
            return "Payment obligation is included in the contract."
        return NOT_SPECIFIED

    @staticmethod
    def _extract_termination_terms(text: str) -> str:
        if "terminate" in text.lower():
            return "Termination rights are included; review notice period, cause, and consequences."
        return NOT_SPECIFIED

    @staticmethod
    def _extract_governing_law(text: str) -> str:
        match = re.search(r"governed by the laws? of ([^.]+)", text, re.IGNORECASE)
        if match:
            return f"Laws of {match.group(1).strip()}"
        if "governing law" in text.lower():
            return "Governing law is addressed in the contract."
        return NOT_SPECIFIED

    @staticmethod
    def _build_executive_summary(parties: str, text: str) -> str:
        snippets = text.strip().splitlines()
        preview = " ".join(snippets[:8])[:500]
        return (
            "This contract appears to establish commercial obligations between the identified parties. "
            f"The extracted text indicates the following key points: {preview}. "
            "AI interpretation should be reviewed by a qualified legal professional."
        )

    @staticmethod
    def _build_plain_language_summary(parties: str, text: str) -> str:
        return (
            "Extracted from contract: The agreement sets out obligations between the parties and includes operational, payment, and risk-related terms. "
            "AI interpretation: This is a general summary for review and should not be treated as legal advice."
        )
