from __future__ import annotations

from pathlib import Path
import json
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from src.config import HUMAN_REVIEW_DISCLAIMER


class ReportGenerator:
    @staticmethod
    def generate_pdf_report(output_path: str | Path, analysis: dict[str, Any]) -> str:
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(str(output_file), pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        story.append(Paragraph("AI Contract Review & Risk Analyzer", styles["Title"]))
        story.append(Spacer(1, 18))
        story.append(Paragraph(f"Contract: {escape(str(analysis.get('filename', 'Unknown')))}", styles["Heading2"]))
        story.append(Paragraph(f"Overall Risk: {escape(str(analysis.get('overall_risk', 'LOW')))}", styles["Heading3"]))
        story.append(Spacer(1, 12))

        summary = analysis.get("summary", {})
        if isinstance(summary, str):
            try:
                summary = json.loads(summary)
            except json.JSONDecodeError:
                summary = {"Summary": summary}
        if not isinstance(summary, dict):
            summary = {"Summary": str(summary)}
        for key, value in summary.items():
            story.append(Paragraph(f"<b>{escape(str(key))}</b>: {escape(str(value))}", styles["BodyText"]))
        story.append(Spacer(1, 12))

        clauses = analysis.get("clauses", [])
        story.append(Paragraph("Important Clauses", styles["Heading2"]))
        for clause in clauses[:5]:
            story.append(Paragraph(f"- {escape(str(clause.get('clause_type', 'Other')))}: {escape(str(clause.get('explanation', '')))}", styles["BodyText"]))
        story.append(Spacer(1, 12))

        obligations = analysis.get("obligations", [])
        story.append(Paragraph("Obligations", styles["Heading2"]))
        for obligation in obligations[:5]:
            story.append(Paragraph(f"- {escape(str(obligation.get('party', '')))}: {escape(str(obligation.get('obligation', '')))}", styles["BodyText"]))
        story.append(Spacer(1, 12))

        risks = analysis.get("risks", [])
        story.append(Paragraph("Risk Analysis", styles["Heading2"]))
        for risk in risks[:5]:
            story.append(Paragraph(f"- {escape(str(risk.get('title', '')))} ({escape(str(risk.get('severity', 'LOW')))})", styles["BodyText"]))
        story.append(Spacer(1, 12))

        story.append(Paragraph("Evidence", styles["Heading2"]))
        for chunk in analysis.get("chunks", [])[:10]:
            source = chunk.get("source_file", "Unknown")
            page = chunk.get("page", 0)
            text = chunk.get("original_text", chunk.get("text", ""))
            story.append(Paragraph(f"{escape(str(source))}, page {escape(str(page))}: {escape(str(text))}", styles["BodyText"]))
        story.append(Spacer(1, 12))

        story.append(Paragraph(escape(HUMAN_REVIEW_DISCLAIMER), styles["BodyText"]))
        doc.build(story)
        return str(output_file)
