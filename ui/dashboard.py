from __future__ import annotations

from collections import Counter
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

from ui.styles import empty_state, page_header, severity_card, metric_row, info_banner


def render_dashboard(analysis: dict[str, Any]) -> None:
    if not analysis:
        empty_state(
            "No Contract Analyzed",
            "Upload a PDF, DOCX, or TXT contract to begin AI-assisted review.",
            "📄"
        )
        return

    summary = analysis.get("summary", {})
    risks = analysis.get("risks", [])
    clauses = analysis.get("clauses", [])
    obligations = analysis.get("obligations", [])
    filename = analysis.get("filename", "Unknown contract")
    
    page_header(
        "Contract Review Overview",
        f"{filename} · {summary.get('Contract Type', 'Contract')} · Source-grounded analysis",
        "03 / OVERVIEW"
    )

    counts = Counter(str(item.get("severity", "LOW")).upper() for item in risks)
    overall_risk = analysis.get("overall_risk", "LOW")
    
    # Enhanced review banner
    if counts["CRITICAL"] > 0:
        attention = "🚨 CRITICAL ATTENTION REQUIRED"
        banner_type = "error"
    elif counts["HIGH"] > 0:
        attention = "⚠️ HIGH PRIORITY REVIEW"
        banner_type = "warning"
    else:
        attention = "✅ REVIEW RECOMMENDED"
        banner_type = "info"
    
    info_banner(
        f"AI-ASSISTED REVIEW INDICATOR · {overall_risk}",
        attention,
        banner_type
    )

    # Key metrics section
    st.markdown("### 📊 At a Glance")
    metric_row([
        ("Risk Items", str(len(risks)), "⚠️"),
        ("Critical/High", str(counts["CRITICAL"] + counts["HIGH"]), "🔴"),
        ("Obligations", str(len(obligations)), "📋"),
        ("Key Clauses", str(len(clauses)), "📌"),
        ("Pages", str(analysis.get("page_count", 0)), "📄"),
    ])

    # Risk summary section
    st.markdown("### Potential Risks Requiring Attention")
    if risks:
        risk_summary = f"Found **{len(risks)} potential risk items** • **{counts['CRITICAL']} critical** • **{counts['HIGH']} high** • **{counts['MEDIUM']} medium** • **{counts['LOW']} low**"
        st.caption(risk_summary)
        
        priority = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
        for risk in sorted(risks, key=lambda item: priority.get(str(item.get("severity", "LOW")).upper(), 4))[:5]:
            severity_card(risk)
    else:
        st.success("🎉 No potential risk indicators were identified in the analyzed text.")

    # Charts and terms
    left, right = st.columns([1, 1], gap="medium")
    
    with left:
        st.markdown("### 📈 Risk Distribution")
        risk_df = pd.DataFrame({
            "Severity": ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
            "Count": [counts["CRITICAL"], counts["HIGH"], counts["MEDIUM"], counts["LOW"]]
        })
        
        fig = px.bar(
            risk_df,
            x="Severity",
            y="Count",
            color="Severity",
            color_discrete_map={
                "CRITICAL": "#ff5757",
                "HIGH": "#ff9f43",
                "MEDIUM": "#ffc107",
                "LOW": "#2ed8b6"
            },
            labels={"Count": "Number of Items"}
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            margin=dict(l=10, r=10, t=20, b=10),
            height=300,
            font=dict(color="rgba(232, 238, 245, 0.8)")
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with right:
        st.markdown("### 📋 Key Contract Terms")
        terms = [
            ("Contract Type", summary.get("Contract Type", "—")),
            ("Parties", summary.get("Parties", "—")),
            ("Effective Date", summary.get("Effective Date", "—")),
            ("Expiration Date", summary.get("Expiration Date", "—")),
            ("Renewal Terms", summary.get("Renewal Terms", "—")),
            ("Payment Terms", summary.get("Payment Terms", "—")),
            ("Termination", summary.get("Termination Terms", "—")),
            ("Governing Law", summary.get("Governing Law", "—")),
        ]
        terms_df = pd.DataFrame(terms, columns=["Term", "Value"])
        st.dataframe(terms_df, hide_index=True, use_container_width=True, height=300)

    # Obligations section
    st.markdown("### 📌 Key Obligations")
    if obligations:
        obligations_df = pd.DataFrame(obligations[:5])[["party", "obligation", "deadline", "page"]]
        obligations_df.columns = ["Party", "Obligation", "Deadline", "Page"]
        st.dataframe(obligations_df, hide_index=True, use_container_width=True)
    else:
        st.info("No obligations were identified in this contract.")

    # Executive summary section
    st.markdown("### 📝 Executive Summary")
    summary_text = summary.get("Executive Summary", "Not specified in the contract.")
    st.markdown(
        f'''<div class="surface" style="background: linear-gradient(135deg, rgba(0, 212, 255, 0.05) 0%, rgba(0, 212, 255, 0.02) 100%); border-left: 4px solid var(--accent);">
            <p style="color: var(--text); line-height: 1.8;">{summary_text}</p>
        </div>''',
        unsafe_allow_html=True,
    )
