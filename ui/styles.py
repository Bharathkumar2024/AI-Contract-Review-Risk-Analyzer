from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import streamlit as st

SEVERITY_COLORS = {
    "CRITICAL": "#ff5757",
    "HIGH": "#ff9f43",
    "MEDIUM": "#ffc107",
    "LOW": "#2ed8b6",
}


def apply_theme() -> None:
    st.markdown(
    """
    <style>
    * {
        box-sizing: border-box;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', 'Cantarell', sans-serif;
    }
    :root {
            --app-bg: #0f1419;
            --surface: #16202b;
            --surface-raised: #1e2a38;
            --surface-soft: #243241;
            --border: #354857;
            --border-light: #42596a;
            --text: #e8eef5;
            --text-secondary: #a9b8c8;
            --muted: #7d8fa0;
            --accent: #00d4ff;
            --accent-soft: #003d4d;
            --accent-hover: #00e6ff;
            --success: #2ed8b6;
            --warning: #ff9f43;
            --danger: #ff5757;
            --info: #4a9eff;
    }
    
    /* Global Styles */
    .stApp { 
        background: linear-gradient(135deg, var(--app-bg) 0%, #131820 100%);
        color: var(--text); 
    }
    
    /* Header */
    [data-testid="stHeader"] { 
        background: rgba(15, 20, 25, 0.8);
        backdrop-filter: blur(10px);
        border-bottom: 1px solid var(--border);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] { 
        background: linear-gradient(180deg, #0d1218 0%, #111925 100%);
        border-right: 1px solid var(--border);
    }
    [data-testid="stSidebar"] * { 
        color: var(--text); 
    }
    [data-testid="stSidebar"] hr {
        border-color: var(--border);
        margin: 1.2rem 0;
    }
    
    /* Main Container */
    [data-testid="stAppViewContainer"] { 
        background: transparent;
        padding-top: 2rem;
    }
    
    /* Headings */
    [data-testid="stAppViewContainer"] h1 { 
        font-size: 2.5rem; 
        font-weight: 700;
        letter-spacing: -0.02em; 
        margin-bottom: .5rem;
        background: linear-gradient(135deg, var(--text) 0%, var(--accent) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    [data-testid="stAppViewContainer"] h2 { 
        font-size: 1.75rem; 
        font-weight: 600;
        letter-spacing: -0.01em; 
        margin-top: 2rem;
        margin-bottom: 1rem;
        color: var(--text);
    }
    [data-testid="stAppViewContainer"] h3 { 
        font-size: 1.2rem; 
        font-weight: 600;
        letter-spacing: 0;
        color: var(--text);
    }
    
    /* Text */
    [data-testid="stMarkdownContainer"] p, 
    [data-testid="stMarkdownContainer"] li { 
        color: var(--text);
        line-height: 1.6;
    }
    
    /* File Uploader */
    [data-testid="stFileUploader"] { 
        background: var(--surface); 
        border: 2px dashed var(--border-light);
        border-radius: 12px; 
        padding: 2rem;
        transition: all 0.3s ease;
    }
    [data-testid="stFileUploader"]:hover { 
        border-color: var(--accent);
        background: var(--surface-raised);
    }
    [data-testid="stFileUploader"] small { 
        color: var(--muted); 
    }
    
    /* Metrics */
    [data-testid="stMetric"] { 
        background: var(--surface-raised); 
        border: 1px solid var(--border);
        border-radius: 12px; 
        padding: 1.5rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(0, 212, 255, 0.05);
    }
    [data-testid="stMetric"]:hover {
        border-color: var(--border-light);
        transform: translateY(-2px);
        box-shadow: 0 8px 12px rgba(0, 212, 255, 0.1);
    }
    [data-testid="stMetricLabel"] { 
        color: var(--muted); 
        font-size: 0.85rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    [data-testid="stMetricValue"] { 
        color: var(--accent);
        font-size: 2.2rem;
        font-weight: 700;
    }
    
    /* Expander */
    [data-testid="stExpander"] { 
        background: var(--surface); 
        border: 1px solid var(--border);
        border-radius: 10px; 
        margin-bottom: 1rem;
        overflow: hidden;
    }
    [data-testid="stExpander"] > div:first-child {
        background: linear-gradient(90deg, var(--surface) 0%, var(--surface-raised) 100%);
    }
    
    /* Data Frame */
    [data-testid="stDataFrame"] { 
        border: 1px solid var(--border);
        border-radius: 10px; 
        overflow: hidden;
    }
    [data-testid="stDataFrame"] td {
        color: var(--text);
        padding: 0.75rem !important;
    }
    [data-testid="stDataFrame"] th {
        background: var(--surface-raised);
        color: var(--accent);
        font-weight: 600;
        padding: 1rem !important;
    }
    
    /* Alerts */
    [data-testid="stAlert"] { 
        border-radius: 10px;
        border-left: 4px solid;
        backdrop-filter: blur(10px);
    }
    
    /* Buttons */
    .stButton > button { 
        border-radius: 8px; 
        min-height: 2.6rem;
        font-weight: 600;
        transition: all 0.3s ease;
        border: none;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-size: 0.9rem;
    }
    .stButton > button[kind="primary"] { 
        background: linear-gradient(135deg, var(--accent) 0%, #00a3cc 100%);
        color: #0f1419; 
        box-shadow: 0 4px 15px rgba(0, 212, 255, 0.3);
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 212, 255, 0.4);
    }
    .stButton > button[kind="secondary"] {
        background: transparent;
        border: 2px solid var(--border-light);
        color: var(--text);
    }
    .stButton > button[kind="secondary"]:hover {
        border-color: var(--accent);
        color: var(--accent);
    }
    .stDownloadButton > button { 
        border: 2px solid var(--accent);
        color: var(--accent);
        background: transparent;
    }
    .stDownloadButton > button:hover {
        background: rgba(0, 212, 255, 0.1);
    }
    
    /* Custom Classes */
    .eyebrow { 
        color: var(--accent); 
        font-size: 0.75rem; 
        font-weight: 700; 
        letter-spacing: .15em; 
        text-transform: uppercase; 
        margin-bottom: 0.8rem;
        display: block;
    }
    
    .muted { 
        color: var(--muted); 
        font-size: 0.95rem;
        font-weight: 400;
    }
    
    .surface { 
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px; 
        padding: 1.5rem;
        transition: all 0.3s ease;
    }
    .surface:hover {
        border-color: var(--border-light);
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
    }
    
    /* Review Banner */
    .review-banner { 
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(0, 212, 255, 0.05) 100%);
        border: 1px solid var(--border-light);
        border-left: 4px solid var(--accent);
        border-radius: 12px; 
        padding: 1.5rem 2rem;
        backdrop-filter: blur(10px);
    }
    .review-banner .status { 
        color: var(--accent); 
        font-size: 0.8rem; 
        font-weight: 700; 
        letter-spacing: .12em;
        text-transform: uppercase;
    }
    .review-banner .headline { 
        color: var(--text); 
        font-size: 1.5rem; 
        font-weight: 700; 
        margin: 0.5rem 0;
    }
    
    /* Risk Cards */
    .risk-card { 
        background: var(--surface);
        border: 1px solid var(--border);
        border-left: 5px solid var(--risk-color);
        border-radius: 10px; 
        padding: 1.3rem 1.5rem; 
        margin: 0.75rem 0;
        transition: all 0.3s ease;
    }
    .risk-card:hover {
        transform: translateX(4px);
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
        border-color: var(--risk-color);
    }
    .risk-card h3 {
        color: var(--text);
        margin: 0.5rem 0 0.25rem 0;
    }
    .risk-pill { 
        color: var(--risk-color); 
        font-size: 0.75rem; 
        font-weight: 800; 
        letter-spacing: .1em;
        text-transform: uppercase;
        display: inline-block;
        padding: 0.35rem 0.7rem;
        background: rgba(255, 87, 87, 0.1);
        border-radius: 4px;
    }
    
    .source-box { 
        background: #0b1218;
        border: 1px solid var(--border);
        border-radius: 8px; 
        padding: 1rem;
        margin: 1rem 0;
    }
    .source-label { 
        color: var(--accent); 
        font-size: 0.75rem; 
        font-weight: 800; 
        letter-spacing: .12em;
        text-transform: uppercase;
        display: block;
        margin-bottom: 0.5rem;
    }
    
    /* Radio Buttons */
    [role="radio"] {
        color: var(--text);
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: var(--surface);
    }
    ::-webkit-scrollbar-thumb {
        background: var(--border-light);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: var(--accent);
    }
    
    /* Responsive Design */
    @media (max-width: 1200px) {
        [data-testid="stAppViewContainer"] h1 { font-size: 2rem; }
        [data-testid="stAppViewContainer"] h2 { font-size: 1.5rem; }
    }
    @media (max-width: 800px) { 
        [data-testid="stAppViewContainer"] h1 { font-size: 1.75rem; }
        [data-testid="stAppViewContainer"] h2 { font-size: 1.25rem; }
        .surface { padding: 1.25rem; }
        .review-banner { padding: 1.25rem 1.5rem; }
        [data-testid="stMetric"] { padding: 1rem; }
    }
    
    /* Selection Text */
    ::selection {
        background: var(--accent);
        color: #0f1419;
    }
    ::-moz-selection {
        background: var(--accent);
        color: #0f1419;
    }
    </style>
        """,
        unsafe_allow_html=True,
    )

def page_header(title: str, subtitle: str | None = None, eyebrow: str | None = None) -> None:
    """Render a professional page header with eyebrow, title, and subtitle."""
    if eyebrow:
        st.markdown(f'<div class="eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.title(title)
    if subtitle:
        st.markdown(f'<div class="muted">{subtitle}</div>', unsafe_allow_html=True)
    st.markdown('<div style="height: 1px; background: linear-gradient(90deg, transparent, var(--border), transparent); margin: 1.5rem 0;"></div>', unsafe_allow_html=True)


def empty_state(title: str = "No contract analyzed", message: str = "Upload a contract to begin AI-assisted review.", icon: str = "📄") -> None:
    """Render an attractive empty state card."""
    st.markdown(
        f'''<div class="surface" style="text-align: center; padding: 3rem 2rem;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">{icon}</div>
            <h3>{title}</h3>
            <div class="muted" style="margin-top: 0.5rem; font-size: 1rem;">{message}</div>
        </div>''',
        unsafe_allow_html=True,
    )


def stat_card(label: str, value: str, icon: str = "📊", color: str = "var(--accent)") -> None:
    """Render a beautiful stat card with icon and value."""
    st.markdown(
        f'''<div class="surface" style="text-align: center; border-left: 4px solid {color};">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">{icon}</div>
            <div class="eyebrow">{label}</div>
            <div style="font-size: 2rem; font-weight: 700; color: {color};">{value}</div>
        </div>''',
        unsafe_allow_html=True,
    )


def severity_card(risk: Mapping[str, Any], show_evidence: bool = True) -> None:
    """Render an enhanced risk card with improved styling and interactions."""
    severity = str(risk.get("severity", "LOW")).upper()
    color = SEVERITY_COLORS.get(severity, SEVERITY_COLORS["LOW"])
    
    # Determine severity icon
    severity_icons = {
        "CRITICAL": "🔴",
        "HIGH": "🟠", 
        "MEDIUM": "🟡",
        "LOW": "🟢",
    }
    icon = severity_icons.get(severity, "⚪")
    
    st.markdown(
        f'<div class="risk-card" style="--risk-color:{color}"><div style="display: flex; align-items: center; gap: 0.75rem;"><span style="font-size: 1.5rem;">{icon}</span><div class="risk-pill">{severity}</div></div>'
        f'<h3 style="margin-top: 0.75rem;">{risk.get("title", "Potential issue")}</h3><div class="muted">{risk.get("category", "Other")} · Page {risk.get("page", 0)}</div>'
        f'<p style="margin-top: 0.5rem;">{risk.get("description", "Human review may be useful.")}</p></div>',
        unsafe_allow_html=True,
    )
    if show_evidence:
        with st.expander("📋 View evidence and recommended review"):
            st.markdown("**Analysis Details:**")
            st.write(risk.get("reason", "Potential issue identified from contract wording."))
            st.markdown('<div class="source-label">📝 SOURCE TEXT</div>', unsafe_allow_html=True)
            st.code(risk.get("source_text", ""), language="text")
            st.divider()
            st.markdown(f"**✓ Recommended review:** {risk.get('recommended_action', 'Review this provision with a qualified legal professional.')}")


def metric_row(metrics: list[tuple[str, Any, str | None]]) -> None:
    """Render a row of metrics with icons."""
    cols = st.columns(len(metrics))
    for col, (label, value, icon) in zip(cols, metrics):
        with col:
            icon_html = f'<div style="font-size: 2rem; margin-bottom: 0.5rem;">{icon}</div>' if icon else ''
            st.markdown(
                f'''<div class="surface">
                    {icon_html}
                    <div class="eyebrow">{label}</div>
                    <div style="font-size: 2.2rem; font-weight: 700; color: var(--accent);">{value}</div>
                </div>''',
                unsafe_allow_html=True,
            )


def info_banner(title: str, message: str, banner_type: str = "info") -> None:
    """Render a styled informational banner."""
    type_colors = {
        "info": ("🔵", "var(--info)", "rgba(74, 158, 255, 0.1)"),
        "warning": ("⚠️", "var(--warning)", "rgba(255, 159, 67, 0.1)"),
        "error": ("❌", "var(--danger)", "rgba(255, 87, 87, 0.1)"),
        "success": ("✅", "var(--success)", "rgba(46, 216, 182, 0.1)"),
    }
    icon, color, bg = type_colors.get(banner_type, type_colors["info"])
    
    st.markdown(
        f'''<div style="background: {bg}; border: 1px solid {color}; border-left: 4px solid {color}; border-radius: 12px; padding: 1.25rem; margin: 1rem 0;">
            <div style="display: flex; align-items: flex-start; gap: 1rem;">
                <span style="font-size: 1.5rem; flex-shrink: 0;">{icon}</span>
                <div>
                    <div style="color: {color}; font-weight: 700; font-size: 0.95rem; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.25rem;">{title}</div>
                    <div class="muted">{message}</div>
                </div>
            </div>
        </div>''',
        unsafe_allow_html=True,
    )
