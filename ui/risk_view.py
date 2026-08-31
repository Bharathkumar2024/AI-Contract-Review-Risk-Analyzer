from __future__ import annotations

from typing import Any
from collections import Counter

import pandas as pd
import plotly.express as px
import streamlit as st

from ui.styles import empty_state, page_header, severity_card, metric_row, info_banner


def render_risk_view(analysis: dict[str, Any]) -> None:
    page_header(
        "Risk Analysis",
        "Potential issues identified by AI-assisted contract review.",
        "05 / RISKS"
    )
    
    risks = analysis.get("risks", [])
    if not risks:
        empty_state(
            "No Potential Risks Detected",
            "✨ This contract appears to have no significant risk indicators.",
            "🎉"
        )
        return

    # Risk statistics
    risk_counts = Counter(str(r.get("severity", "LOW")).upper() for r in risks)
    
    st.markdown("### 📊 Risk Summary")
    metric_row([
        ("Total Risks", str(len(risks)), "⚠️"),
        ("Critical", str(risk_counts["CRITICAL"]), "🔴"),
        ("High", str(risk_counts["HIGH"]), "🟠"),
        ("Medium", str(risk_counts["MEDIUM"]), "🟡"),
        ("Low", str(risk_counts["LOW"]), "🟢"),
    ])

    # Filters
    st.markdown("### 🔍 Filter & Search")
    col1, col2 = st.columns(2)
    
    with col1:
        severity_filter = st.selectbox(
            "Filter by severity",
            ["All", "CRITICAL", "HIGH", "MEDIUM", "LOW"],
            key="severity_filter"
        )
    
    with col2:
        category_filter = st.selectbox(
            "Filter by category",
            ["All"] + sorted({risk.get("category", "Other") for risk in risks}),
            key="category_filter"
        )

    # Apply filters
    filtered = risks
    if severity_filter != "All":
        filtered = [risk for risk in filtered if str(risk.get("severity", "LOW")).upper() == severity_filter]
    if category_filter != "All":
        filtered = [risk for risk in filtered if risk.get("category") == category_filter]

    # Show filtered results count
    st.caption(f"📋 Showing {len(filtered)} of {len(risks)} risk items")

    # Risk table
    if filtered:
        risk_df = pd.DataFrame(filtered)
        display_cols = ["severity", "title", "category", "confidence", "page"]
        if all(col in risk_df.columns for col in display_cols):
            risk_df_display = risk_df[display_cols].copy()
            risk_df_display.columns = ["Severity", "Title", "Category", "Confidence", "Page"]
            st.dataframe(risk_df_display, hide_index=True, use_container_width=True)

    # Risk details
    st.markdown("### 🔎 Risk Details")
    if filtered:
        for risk in filtered:
            severity_card(risk, show_evidence=True)
    else:
        info_banner(
            "No Matching Risks",
            "No risks match the selected filters.",
            "info"
        )

    # Risk distribution chart
    st.markdown("### 📈 Risk Distribution")
    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        risk_severity_counts = Counter(str(r.get("severity", "LOW")).upper() for r in filtered)
        chart_df = pd.DataFrame({
            "Severity": ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
            "Count": [
                risk_severity_counts.get("CRITICAL", 0),
                risk_severity_counts.get("HIGH", 0),
                risk_severity_counts.get("MEDIUM", 0),
                risk_severity_counts.get("LOW", 0)
            ]
        })
        
        fig = px.bar(
            chart_df,
            x="Severity",
            y="Count",
            color="Severity",
            color_discrete_map={
                "CRITICAL": "#ff5757",
                "HIGH": "#ff9f43",
                "MEDIUM": "#ffc107",
                "LOW": "#2ed8b6"
            },
            labels={"Count": "Number of Risks"}
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            margin=dict(l=10, r=10, t=20, b=10),
            height=350,
            font=dict(color="rgba(232, 238, 245, 0.8)")
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 📂 By Category")
        category_counts = Counter(r.get("category", "Other") for r in filtered)
        cat_df = pd.DataFrame({
            "Category": list(category_counts.keys()),
            "Count": list(category_counts.values())
        })
        
        fig_pie = px.pie(
            cat_df,
            values="Count",
            names="Category",
            hole=0.4
        )
        fig_pie.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=20, b=10),
            height=350,
            font=dict(color="rgba(232, 238, 245, 0.8)")
        )
        st.plotly_chart(fig_pie, use_container_width=True)
