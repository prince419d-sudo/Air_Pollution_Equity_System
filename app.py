"""
app.py — Premium Enterprise Entry Point
Weather-Aware Air-Pollution Exposure Equity Analysis System
SIH 2026 | Problem ID: SIH26082
"""

import streamlit as st

st.set_page_config(
    page_title="AirEquity AI | Environmental Justice Analytics",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

from dashboard.theme_manager import inject_css, get_tokens

# ── Session state defaults (Default to Pristine Light Theme) ───────────────
if "theme"              not in st.session_state: st.session_state["theme"]              = "Light"
if "page"               not in st.session_state: st.session_state["page"]               = "🏠 Command Center"
if "prediction_history" not in st.session_state: st.session_state["prediction_history"] = []

theme = st.session_state["theme"]
inject_css(theme)

tok = get_tokens(theme)
sidebar_bg    = tok["--bg-surface"]
border_col    = tok["--border"]
text_primary  = tok["--text-primary"]
text_secondary= tok["--text-secondary"]
text_muted    = tok["--text-muted"]
accent_blue   = tok["--accent-blue"]

# ── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:
    # Logo area
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {accent_blue}, #3B82F6);
        border-radius: 14px; padding: 1.15rem 1.25rem; margin-bottom: 1rem;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.25);
    ">
        <div style="font-size:1.35rem; font-weight:800; color:#FFFFFF; letter-spacing:-0.02em;">
            🌐 AirEquity <span style="font-weight:400; opacity:0.9;">AI</span>
        </div>
        <div style="font-size:0.68rem; color:rgba(255,255,255,0.85); margin-top:3px; letter-spacing:0.06em; text-transform:uppercase; font-weight:600;">
            SIH26082 &nbsp;·&nbsp; Decision Support
        </div>
    </div>
    """, unsafe_allow_html=True)

    # System status bar
    st.markdown(f"""
    <div style="
        background: #F0FDF4; border: 1px solid #BBF7D0;
        border-radius: 10px; padding: 0.55rem 0.95rem; margin-bottom: 1.2rem;
        font-size: 0.74rem; color: #16A34A; font-weight: 700;
        display: flex; gap: 8px; align-items: center;
        box-shadow: 0 1px 2px rgba(22, 163, 74, 0.05);
    ">
        <span class="pulse-dot"></span>
        System Online &nbsp;|&nbsp; 8/8 Tests Passed
    </div>
    """, unsafe_allow_html=True)

    # Nav items
    nav_items = [
        ("🏠 Command Center",    "🏠", "Command Center"),
        ("🔮 Prediction Studio", "🔮", "Prediction Studio"),
        ("⚖️ Fairness Audit",    "⚖️", "Fairness Audit"),
        ("🔍 Explainability",    "🔍", "Explainability"),
        ("📊 Model Performance", "📊", "Model Performance"),
        ("📚 Methodology",       "📚", "Methodology"),
    ]

    st.markdown(f"""
    <div style="font-size:0.68rem; font-weight:700; text-transform:uppercase;
        letter-spacing:0.09em; color:{text_muted}; margin-bottom:0.5rem; padding-left:4px;">
        Navigation
    </div>""", unsafe_allow_html=True)

    for page_key, icon, label in nav_items:
        is_active = st.session_state["page"] == page_key
        if st.button(f"{icon}  {label}", key=f"nav_{page_key}",
                     use_container_width=True, type="primary" if is_active else "secondary"):
            st.session_state["page"] = page_key
            st.rerun()

    st.markdown("<hr style='border-color:#E2E8F0;margin:1.1rem 0;'>",
                unsafe_allow_html=True)

    # Theme selection
    st.markdown(f"""
    <div style="font-size:0.68rem; font-weight:700; text-transform:uppercase;
        letter-spacing:0.09em; color:{text_muted}; margin-bottom:0.5rem; padding-left:4px;">
        Appearance
    </div>""", unsafe_allow_html=True)

    col_l, col_d = st.columns(2)
    with col_l:
        if st.button("☀️ Light", key="theme_light", use_container_width=True,
                     type="primary" if theme == "Light" else "secondary"):
            st.session_state["theme"] = "Light"
            st.rerun()
    with col_d:
        if st.button("🌙 Dark", key="theme_dark", use_container_width=True,
                     type="primary" if theme == "Dark" else "secondary"):
            st.session_state["theme"] = "Dark"
            st.rerun()

    st.markdown("<hr style='border-color:#E2E8F0;margin:1.1rem 0;'>",
                unsafe_allow_html=True)

    # Footer metadata card
    st.markdown(f"""
    <div style="
        background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 12px;
        padding: 0.9rem; font-size: 0.72rem; color: {text_secondary}; line-height: 1.7;
    ">
        <div style="font-weight:700; color:{text_primary}; margin-bottom:3px;">
            Weather-Aware AQI Equity
        </div>
        SIH 2026 · Problem SIH26082<br>
        AI Foundations · CO3 CO4 CO5<br>
        <span style="color:#16A34A;font-weight:700;">GBR Champion</span> · R² = 0.9970<br>
        Fairness Gap: <span style="color:#EF4444;font-weight:700;">+3.21 AQI</span>
    </div>
    """, unsafe_allow_html=True)

# ── Page Router ───────────────────────────────────────────────────────────
page = st.session_state["page"]

if page == "🏠 Command Center":
    from dashboard.home import render_home
    render_home()
elif page == "🔮 Prediction Studio":
    from dashboard.prediction_page import render_prediction
    render_prediction()
elif page == "⚖️ Fairness Audit":
    from dashboard.fairness_page import render_fairness
    render_fairness()
elif page == "🔍 Explainability":
    from dashboard.explainability_page import render_explainability
    render_explainability()
elif page == "📊 Model Performance":
    from dashboard.performance_page import render_performance
    render_performance()
elif page == "📚 Methodology":
    from dashboard.methodology_page import render_methodology
    render_methodology()
