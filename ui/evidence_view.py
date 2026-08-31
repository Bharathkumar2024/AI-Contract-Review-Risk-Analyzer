from __future__ import annotations

from typing import Any

import streamlit as st

from ui.styles import empty_state, page_header, info_banner


def render_evidence_view(analysis: dict[str, Any]) -> None:
    page_header(
        "Evidence Explorer",
        "Review the contract text supporting each AI-generated finding.",
        "08 / EVIDENCE"
    )
    
    if not analysis:
        empty_state(
            "No Evidence Available",
            "Upload and analyze a contract to explore evidence.",
            "🔍"
        )
        return

    chunks = analysis.get("chunks", [])
    if not chunks:
        info_banner(
            "No Evidence Found",
            "No contract sections were extracted for this analysis.",
            "info"
        )
        return

    # Search evidence
    st.markdown("### 🔍 Search Evidence")
    search = st.text_input(
        "Search evidence",
        placeholder="Search source text, section, or page number...",
        key="evidence_search"
    )

    # Filter chunks based on search
    filtered_chunks = []
    for chunk in chunks[:20]:  # Limit to first 20 for performance
        haystack = " ".join(str(chunk.get(key, "")) for key in ["text", "section", "source_file", "page"]).lower()
        if not search or search.lower() in haystack:
            filtered_chunks.append(chunk)

    # Show results count
    st.caption(f"📋 Showing {len(filtered_chunks)} of {len(chunks)} source text sections")

    if filtered_chunks:
        # Display evidence sections
        st.markdown("### 📝 Source Text Sections")
        for idx, chunk in enumerate(filtered_chunks, 1):
            source_file = chunk.get("source_file", "Unknown")
            page = chunk.get("page", "—")
            section = chunk.get("section", "Unclassified section")
            text = chunk.get("text", "")
            
            with st.expander(
                f"📄 {idx}. {section} · Page {page}",
                expanded=False
            ):
                # Metadata
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.caption(f"📁 File: {source_file}")
                with col2:
                    st.caption(f"📌 Page: {page}")
                with col3:
                    st.caption(f"📂 Section: {section}")
                
                st.divider()
                
                # Source text
                st.markdown("#### Source Text")
                st.code(text, language="text")
    else:
        info_banner(
            "No Matching Evidence",
            "No sections match your search criteria.",
            "info"
        )
