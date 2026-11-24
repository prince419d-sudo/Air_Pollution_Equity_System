"""
app.py — Premium Entry Point
Weather-Aware Air-Pollution Exposure Equity Analysis System
SIH 2026 | Problem ID: SIH26082
"""

import streamlit as st
st.set_page_config(
    page_title="AirEquity AI | SIH26082",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

from dashboard.theme_manager import inject_css, get_tokens

# ── Session state defaults ─────────────────────────────────────────────────
if "theme"              not in st.session_state: st.session_state["theme"]              = "Dark"
if "page"               not in st.session_state: st.session_state["page"]               = "🏠 Command Center"
if "prediction_history" not in st.session_state: st.session_state["prediction_history"] = []

theme = st.session_state["theme"]
inject_css(theme)

tok = get_tokens(theme)
sidebar_bg    = tok["--bg-surface"]
border_col    = tok["--border"]
text_primary  = tok["--text-primary"]
text_muted    = tok["--text-muted"]
accent_blue   = tok["--accent-blue"]

# ── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:
    # Logo area
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg,{accent_blue},#06b6d4);
        border-radius: 14px; padding: 1.1rem 1.2rem; margin-bottom: 1rem;
        box-shadow: 0 6px 20px rgba(59,130,246,0.35);
    ">
        <div style="font-size:1.3rem; font-weight:900; color:#fff; letter-spacing:-0.02em;">
            🌐 AirEquity <span style="font-weight:300;">AI</span>
        </div>
        <div style="font-size:0.68rem; color:rgba(255,255,255,0.75); margin-top:3px; letter-spacing:0.06em; text-transform:uppercase;">
            SIH26082 &nbsp;·&nbsp; AI Foundations
        </div>
    </div>
    """, unsafe_allow_html=True)

    # System status bar
    st.markdown(f"""
    <div style="
        background: rgba(16,185,129,0.1); border:1px solid rgba(16,185,129,0.25);
        border-radius: 9px; padding: 0.5rem 0.9rem; margin-bottom: 1.2rem;
        font-size: 0.72rem; color: #10b981; font-weight: 600;
        display: flex; gap: 8px; align-items: center;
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
    <div style="font-size:0.65rem; font-weight:700; text-transform:uppercase;
        letter-spacing:0.1em; color:{text_muted}; margin-bottom:0.5rem; padding-left:4px;">
        Navigation
    </div>""", unsafe_allow_html=True)

    for page_key, icon, label in nav_items:
        is_active = st.session_state["page"] == page_key
        if is_active:
            btn_style = f"""
                background: linear-gradient(135deg,{accent_blue}22,#06b6d422);
                border: 1px solid {accent_blue}55;
                border-radius: 10px; padding: 0.6rem 0.9rem; margin-bottom: 4px;
                cursor: pointer; font-weight: 700; font-size: 0.85rem;
                color: {accent_blue}; display: flex; align-items: center; gap: 9px;
            """
        else:
            btn_style = f"""
                background: transparent; border: 1px solid transparent;
                border-radius: 10px; padding: 0.6rem 0.9rem; margin-bottom: 4px;
                cursor: pointer; font-weight: 500; font-size: 0.84rem;
                color: {text_muted}; display: flex; align-items: center; gap: 9px;
                transition: all 0.2s;
            """
        if st.button(f"{icon}  {label}", key=f"nav_{page_key}",
                     use_container_width=True):
            st.session_state["page"] = page_key
            st.rerun()

    st.markdown("<hr style='border-color:rgba(99,120,180,0.15);margin:1rem 0;'>",
                unsafe_allow_html=True)

    # Theme toggle
    st.markdown(f"""
    <div style="font-size:0.65rem; font-weight:700; text-transform:uppercase;
        letter-spacing:0.1em; color:{text_muted}; margin-bottom:0.5rem; padding-left:4px;">
        Appearance
    </div>""", unsafe_allow_html=True)

    col_d, col_l = st.columns(2)
    with col_d:
        if st.button("🌙 Dark", key="theme_dark", use_container_width=True):
            st.session_state["theme"] = "Dark"
            st.rerun()
    with col_l:
        if st.button("☀️ Light", key="theme_light", use_container_width=True):
            st.session_state["theme"] = "Light"
            st.rerun()

    st.markdown("<hr style='border-color:rgba(99,120,180,0.15);margin:1rem 0;'>",
                unsafe_allow_html=True)

    # Footer
    st.markdown(f"""
    <div style="font-size:0.68rem; color:{text_muted}; line-height:1.7; padding:0 4px;">
        <div style="font-weight:600; color:{text_primary}; margin-bottom:4px;">
            Weather-Aware AQI Equity
        </div>
        SIH 2026 · Problem SIH26082<br>
        AI Foundations · CO3 CO4 CO5<br>
        <span style="color:#10b981;">GBR Champion</span> · R² = 0.9970<br>
        Fairness Gap: <span style="color:#ef4444;">+3.21 AQI</span>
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
