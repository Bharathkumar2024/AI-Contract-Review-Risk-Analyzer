from __future__ import annotations

from typing import Any
from collections import Counter

import pandas as pd
import streamlit as st

from ui.styles import empty_state, page_header, info_banner, metric_row


def render_obligation_view(analysis: dict[str, Any]) -> None:
    page_header(
        "Contract Obligations",
        "Responsibilities identified from the uploaded contract.",
        "07 / OBLIGATIONS"
    )
    
    obligations = analysis.get("obligations", [])
    if not obligations:
        empty_state(
            "No Obligations Identified",
            "No contractual obligations were extracted from this contract.",
            "✓"
        )
        return

    # Obligation statistics
    parties = Counter(o.get("party", "Unknown") for o in obligations)
    frequencies = Counter(o.get("frequency", "One-time") for o in obligations)
    
    st.markdown("### 📊 Obligation Summary")
    metric_row([
        ("Total Obligations", str(len(obligations)), "📋"),
        ("Parties", str(len(parties)), "👥"),
        ("Types", str(len(set(o.get("frequency", "One-time") for o in obligations))), "🏷️"),
    ])

    # Search and filters
    st.markdown("### 🔍 Search & Filter")
    col1, col2 = st.columns(2)
    
    with col1:
        search = st.text_input(
            "Search obligations",
            placeholder="🔍 Search party, obligation, or deadline...",
            key="obligation_search"
        )
    
    with col2:
        party_filter = st.selectbox(
            "Filter by party",
            ["All"] + sorted(parties.keys()),
            key="party_filter"
        )

    # Apply filters
    filtered = obligations
    
    if search:
        filtered = [
            obs for obs in filtered
            if search.lower() in str(obs.get("obligation", "")).lower()
            or search.lower() in str(obs.get("party", "")).lower()
            or search.lower() in str(obs.get("deadline", "")).lower()
        ]
    
    if party_filter != "All":
        filtered = [obs for obs in filtered if obs.get("party") == party_filter]

    # Show results count
    st.caption(f"📋 Found {len(filtered)} of {len(obligations)} obligations")

    # Display obligations table
    if filtered:
        df = pd.DataFrame(filtered)
        display_cols = ["party", "obligation", "deadline", "frequency", "consequence", "page"]
        if all(col in df.columns for col in display_cols):
            df_display = df[display_cols].copy()
            df_display.columns = ["Party", "Obligation", "Deadline", "Frequency", "Consequence", "Page"]
            st.dataframe(df_display, hide_index=True, use_container_width=True)

    # Display detailed obligation cards
    st.markdown("### 📝 Obligation Details")
    if filtered:
        for idx, obligation in enumerate(filtered, 1):
            party = obligation.get("party", "Unknown")
            obl_text = obligation.get("obligation", "")
            deadline = obligation.get("deadline", "—")
            frequency = obligation.get("frequency", "One-time")
            consequence = obligation.get("consequence", "—")
            page = obligation.get("page", "—")
            source = obligation.get("source", "")
            
            # Determine icon based on deadline urgency
            if deadline and deadline.lower() not in ["—", "unspecified", "none", ""]:
                icon = "⏰"
            else:
                icon = "📌"
            
            with st.expander(
                f"{icon} {party} · {frequency} · Page {page}",
                expanded=False
            ):
                # Obligation text
                st.markdown("#### Obligation")
                st.markdown(
                    f'''<div class="surface" style="background: linear-gradient(135deg, rgba(0, 212, 255, 0.05) 0%, rgba(0, 212, 255, 0.02) 100%); border-left: 4px solid var(--accent);">
                        <p style="color: var(--text); margin: 0;">{obl_text}</p>
                    </div>''',
                    unsafe_allow_html=True,
                )
                
                # Details in columns
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown("**Party**")
                    st.caption(party)
                with col2:
                    st.markdown("**Deadline**")
                    st.caption(deadline)
                with col3:
                    st.markdown("**Frequency**")
                    st.caption(frequency)
                
                # Consequence
                st.markdown("**Consequence**")
                st.caption(consequence)
                
                # Source text
                if source:
                    st.markdown("**Source Text**")
                    st.code(source, language="text")
    else:
        info_banner(
            "No Matching Obligations",
            "No obligations match your search criteria or filters.",
            "info"
        )
