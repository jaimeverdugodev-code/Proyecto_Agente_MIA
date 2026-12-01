"""Layout y estilos compartidos para Streamlit (modo oscuro, centrado en agente)."""

from __future__ import annotations

import streamlit as st


APP_CSS = """
<style>
    .stApp { background: #0b1220; color: #e5edf7; }
    .block-container { padding-top: 1rem; padding-bottom: 2rem; max-width: 1450px; }
    h1, h2, h3, h4, h5, h6, p, li, label, span, div { color: #e5edf7; }
    .pw-muted { color: #9fb0c7 !important; font-size: 0.95rem; }
    .pw-card {
        background: #162033; border: 1px solid #26344d; border-radius: 14px;
        padding: 1rem 1.1rem; margin-bottom: 1rem; box-shadow: 0 1px 2px rgba(0,0,0,0.25);
    }
    .pw-agent {
        background: linear-gradient(135deg, #182743 0%, #132038 100%);
        border: 1px solid #35507a; border-radius: 16px; padding: 1.2rem; margin-bottom: 1rem;
    }
    .pw-badge { display:inline-block; padding: .2rem .55rem; border-radius: 999px; font-size: .75rem; font-weight:600; margin-right:.3rem; }
    .pw-ok { background:#163b2a; color:#86efac; border:1px solid #1f6b45; }
    .pw-warn { background:#3b2f12; color:#fcd34d; border:1px solid #7c5d14; }
    .pw-info { background:#172554; color:#93c5fd; border:1px solid #1d4ed8; }
    .pw-danger { background:#3b1717; color:#fca5a5; border:1px solid #7f1d1d; }
    [data-testid="stMetric"] { background: #162033; border: 1px solid #26344d; padding: 0.8rem; border-radius: 12px; }
    [data-testid="stMetricLabel"] p, [data-testid="stMetricValue"] div { color: #e5edf7 !important; }
    .disclaimer { background:#2a2114; border:1px solid #7c5d14; color:#fde68a; padding:.75rem 1rem; border-radius:10px; }
    div[data-testid="stSidebarContent"] { background: #111827; border-right: 1px solid #26344d; }
    div[data-testid="stSidebarContent"] * { color: #e5edf7 !important; }
    .stButton>button { border-radius: 10px; font-weight: 600; }
    .stTextInput input, .stNumberInput input, .stTextArea textarea, div[data-baseweb="select"] > div {
        background: #0f172a !important; color: #e5edf7 !important; border-color: #334155 !important;
    }
    .stChatMessage { background: #162033; border: 1px solid #26344d; border-radius: 12px; }
    .stAlert { border-radius: 10px; }
    a { color: #93c5fd !important; }
    .pw-step { padding: .55rem .7rem; border-radius: 10px; background:#0f172a; border:1px solid #26344d; margin-bottom:.4rem; }
</style>
"""


def apply_style() -> None:
    st.markdown(APP_CSS, unsafe_allow_html=True)


def page_header(title: str, subtitle: str) -> None:
    st.markdown(f"# {title}")
    st.markdown(f"<div class='pw-muted'>{subtitle}</div>", unsafe_allow_html=True)
    st.write("")


def status_badge(ok: bool, ok_text: str, bad_text: str) -> str:
    cls = "pw-ok" if ok else "pw-warn"
    text = ok_text if ok else bad_text
    return f"<span class='pw-badge {cls}'>{text}</span>"


def badge(text: str, kind: str = "info") -> str:
    return f"<span class='pw-badge pw-{kind}'>{text}</span>"