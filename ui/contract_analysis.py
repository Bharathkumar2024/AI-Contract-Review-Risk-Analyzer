from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from ui.styles import empty_state, page_header, info_banner


def render_contract_analysis(analysis: dict[str, Any]) -> None:
    if not analysis:
        empty_state(
            "No Contract Analyzed",
            "Upload and analyze a contract to view the contract overview.",
            "📑"
        )
        return

    summary = analysis.get("summary", {})
    page_header(
        "Contract Analysis",
        "Contract overview, commercial terms, and source-grounded findings.",
        "04 / ANALYSIS"
    )
    
    # Metadata section
    st.markdown("### 📋 Contract Metadata")
    metadata = [
        ("Contract Type", summary.get("Contract Type", "—")),
        ("Parties", summary.get("Parties", "—")),
        ("Effective Date", summary.get("Effective Date", "—")),
        ("Expiration Date", summary.get("Expiration Date", "—")),
        ("Renewal Terms", summary.get("Renewal Terms", "—")),
        ("Payment Terms", summary.get("Payment Terms", "—")),
        ("Termination", summary.get("Termination Terms", "—")),
        ("Governing Law", summary.get("Governing Law", "—")),
    ]
    metadata_df = pd.DataFrame(metadata, columns=["Field", "Value"])
    st.dataframe(metadata_df, hide_index=True, use_container_width=True)

    # Executive summary
    st.markdown("### 📝 Executive Summary")
    exec_summary = summary.get("Executive Summary", "Not available.")
    st.markdown(
        f'''<div class="surface" style="background: linear-gradient(135deg, rgba(0, 212, 255, 0.05) 0%, rgba(0, 212, 255, 0.02) 100%); border-left: 4px solid var(--accent);">
            <p style="color: var(--text); line-height: 1.8; margin: 0;">{exec_summary}</p>
        </div>''',
        unsafe_allow_html=True,
    )

    # Plain-language summary
    st.markdown("### 🔍 Plain-Language Summary")
    plain_lang = summary.get("Plain-Language Summary", "Not available.")
    st.markdown(
        f'''<div class="surface" style="background: linear-gradient(135deg, rgba(46, 216, 182, 0.05) 0%, rgba(46, 216, 182, 0.02) 100%); border-left: 4px solid var(--success);">
            <p style="color: var(--text); line-height: 1.8; margin: 0;">{plain_lang}</p>
        </div>''',
        unsafe_allow_html=True,
    )

    # Key findings
    st.markdown("### ✨ Key Findings")
    findings = summary.get("Main Obligations", [])
    
    if findings:
        if isinstance(findings, list):
            for i, item in enumerate(findings, 1):
                st.markdown(
                    f'''<div class="surface" style="border-left: 4px solid var(--accent); background: linear-gradient(90deg, rgba(0, 212, 255, 0.08) 0%, transparent 100%);">
                        <div style="display: flex; gap: 1rem;">
                            <div style="color: var(--accent); font-weight: 700; min-width: 2rem;">{i:02d}</div>
                            <div style="color: var(--text); line-height: 1.6;">{item}</div>
                        </div>
                    </div>''',
                    unsafe_allow_html=True,
                )
        else:
            st.write(findings)
    else:
        info_banner(
            "No Findings",
            "No key findings were extracted from this contract.",
            "info"
        )
