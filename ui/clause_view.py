from __future__ import annotations

from typing import Any
from collections import Counter

import streamlit as st

from ui.styles import empty_state, page_header, info_banner


def render_clause_view(analysis: dict[str, Any]) -> None:
    page_header(
        "Important Contract Clauses",
        "Search and inspect source text behind identified clause categories.",
        "06 / CLAUSES"
    )
    
    clauses = analysis.get("clauses", [])
    if not clauses:
        empty_state(
            "No Clauses Available",
            "No significant clauses were identified in this contract.",
            "📋"
        )
        return

    # Clause statistics
    clause_types = Counter(clause.get("clause_type", clause.get("type", "Other")) for clause in clauses)
    
    st.markdown("### 📊 Clause Summary")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Clauses", len(clauses))
    with col2:
        avg_confidence = sum(c.get("confidence", 0.0) for c in clauses) / len(clauses) if clauses else 0
        st.metric("Avg Confidence", f"{avg_confidence:.1%}")
    with col3:
        unique_types = len(clause_types)
        st.metric("Clause Types", unique_types)

    # Filters and search
    st.markdown("### 🔍 Filter & Search")
    col1, col2 = st.columns([1, 2])
    
    with col1:
        types = sorted(clause_types.keys())
        selected_type = st.selectbox(
            "Filter by clause type",
            ["All"] + types,
            key="clause_type_filter"
        )
    
    with col2:
        search = st.text_input(
            "Search clauses",
            placeholder="🔍 Search type, summary, or explanation...",
            key="clause_search"
        )

    # Apply filters
    filtered = clauses
    
    if search:
        filtered = [
            clause for clause in filtered
            if search.lower() in str(clause.get("clause_type", clause.get("type", "Other"))).lower()
            or search.lower() in str(clause.get("explanation", clause.get("summary", ""))).lower()
            or search.lower() in str(clause.get("plain_language_explanation", "")).lower()
        ]
    
    if selected_type != "All":
        filtered = [
            clause for clause in filtered
            if clause.get("clause_type", clause.get("type")) == selected_type
        ]

    # Show results count
    st.caption(f"📋 Found {len(filtered)} of {len(clauses)} clauses")

    # Display clauses
    if filtered:
        for idx, clause in enumerate(filtered, 1):
            clause_type = clause.get("clause_type", clause.get("type", "Other"))
            confidence = clause.get("confidence", 0.0)
            confidence_pct = f"{confidence:.0%}" if confidence else "—"
            page_num = clause.get("page", "—")
            
            # Color-coded confidence
            conf_color = "#2ed8b6" if confidence > 0.8 else "#ffc107" if confidence > 0.6 else "#ff9f43"
            
            with st.expander(
                f"📌 {clause_type} · Confidence: {confidence_pct} · Page {page_num}",
                expanded=False
            ):
                # Summary
                st.markdown("#### Summary")
                summary = clause.get("summary", clause.get("explanation", ""))
                st.markdown(
                    f'''<div class="surface" style="background: linear-gradient(135deg, rgba(0, 212, 255, 0.05) 0%, rgba(0, 212, 255, 0.02) 100%); border-left: 4px solid var(--accent);">
                        <p style="color: var(--text); margin: 0;">{summary}</p>
                    </div>''',
                    unsafe_allow_html=True,
                )
                
                # Plain-language explanation
                st.markdown("#### Plain-Language Explanation")
                plain_lang = clause.get("plain_language_explanation", clause.get("explanation", ""))
                st.write(plain_lang)
                
                # Metadata
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.caption(f"📄 Page: {page_num}")
                with col2:
                    st.caption(f"✓ Confidence: {confidence_pct}")
                with col3:
                    st.caption(f"🏷️ Type: {clause_type}")
                
                # Source text
                st.markdown("#### 📝 Source Text")
                source = clause.get("source_text", clause.get("source", ""))
                st.code(source, language="text")
    else:
        info_banner(
            "No Matching Clauses",
            "No clauses match your search criteria or filters.",
            "info"
        )
