from __future__ import annotations

import re
from typing import Any


RISK_RULES = [
    ("unlimited liability", "Liability", "HIGH", "Unlimited Liability", "The clause appears to create broad liability without a clear cap.", "Review whether a liability cap or exclusion should apply."),
    ("uncapped liability", "Liability", "HIGH", "Uncapped Liability", "The clause appears to create uncapped exposure for losses.", "Review whether the liability cap is reasonable and enforceable."),
    ("automatic renewal", "Commercial", "MEDIUM", "Automatic Renewal", "The agreement may renew automatically without explicit action.", "Confirm the renewal process and notice deadlines."),
    ("indemnification", "Legal", "HIGH", "Indemnification", "The clause may require one party to compensate another for losses or claims.", "Assess whether the indemnity scope and limits are acceptable."),
    ("non-compete", "Commercial", "HIGH", "Non-Compete", "The agreement may restrict the parties' future business activities.", "Assess whether the duration and geographic scope are reasonable."),
    ("non-solicitation", "Commercial", "MEDIUM", "Non-Solicitation", "The clause may limit solicitation of employees or customers.", "Confirm whether the scope and duration are proportionate."),
    ("liquidated damages", "Financial", "HIGH", "Liquidated Damages", "The clause may impose a pre-agreed monetary penalty.", "Confirm the formula and whether it is commercially balanced."),
    ("penalty", "Financial", "HIGH", "Penalty Clause", "The clause may impose financial penalties for breach.", "Review whether the penalty is proportionate and enforceable."),
    ("personal data", "Privacy", "HIGH", "Personal Data Handling", "The clause may involve handling personal data and related responsibilities.", "Confirm data handling, notice, and breach response requirements."),
    ("data breach", "Security", "HIGH", "Data Breach", "The clause may address breach response obligations or notification duties.", "Review the incident reporting and remediation process."),
    ("confidential information", "Legal", "MEDIUM", "Confidential Information", "The clause may require protection of sensitive business information.", "Confirm the scope of confidentiality obligations and exclusions."),
    ("termination without cause", "Termination", "HIGH", "Termination Without Cause", "The contract may allow termination without a specified cause.", "Review notice period and operational impact."),
    ("short notice period", "Termination", "MEDIUM", "Short Notice Period", "The contract may permit termination with a short notice period.", "Review whether the notice period is commercially reasonable."),
    ("governing law", "Legal", "MEDIUM", "Governing Law", "The clause may determine the jurisdiction that governs the contract.", "Confirm the governing law and any forum selection issues."),
    ("arbitration", "Legal", "MEDIUM", "Arbitration", "The agreement may require arbitration for disputes.", "Review the arbitration rules and venue."),
    ("jurisdiction", "Legal", "MEDIUM", "Jurisdiction", "The agreement may limit the forum for disputes.", "Review whether the selected jurisdiction is acceptable."),
    ("insurance requirements", "Security", "MEDIUM", "Insurance Requirements", "The clause may require specific coverage or proof of insurance.", "Verify coverage levels and notice obligations."),
    ("intellectual property assignment", "Intellectual Property", "HIGH", "IP Assignment", "The clause may assign ownership of intellectual property to another party.", "Review whether any carve-outs or licenses are needed."),
]

RISK_ALIASES = {
    "automatic renewal": ["automatic renewal", "renew automatically", "auto-renew"],
    "indemnification": ["indemnification", "indemnify", "indemnity"],
    "intellectual property assignment": ["intellectual property assignment", "assigns all intellectual property", "ip assignment"],
    "insurance requirements": ["insurance requirements", "maintain insurance", "certificate of insurance"],
}


class RiskAnalyzer:
    @staticmethod
    def detect_rules(chunks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        risks: list[dict[str, Any]] = []
        for chunk in chunks:
            text = chunk.get("text", "")
            for pattern, category, severity, title, description, action in RISK_RULES:
                aliases = RISK_ALIASES.get(pattern, [pattern])
                if any(alias in text.lower() for alias in aliases):
                    risks.append({
                        "category": category,
                        "severity": severity,
                        "title": title,
                        "description": description,
                        "reason": f"The contract includes wording related to '{pattern}' which may require review.",
                        "confidence": 0.72,
                        "source_text": text,
                        "page": chunk.get("page", 0),
                        "recommended_action": action,
                    })
        deduped: list[dict[str, Any]] = []
        seen: set[str] = set()
        for item in risks:
            key = (item["title"], item["page"], item["source_text"][:120])
            if key in seen:
                continue
            seen.add(key)
            deduped.append(item)
        return deduped

    @staticmethod
    def overall_risk(risks: list[dict[str, Any]]) -> str:
        if not risks:
            return "LOW"
        severities = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
        max_score = max(severities.get(r.get("severity", "LOW"), 1) for r in risks)
        if max_score >= 4:
            return "CRITICAL"
        if max_score >= 3:
            return "HIGH"
        if max_score >= 2:
            return "MEDIUM"
        return "LOW"
