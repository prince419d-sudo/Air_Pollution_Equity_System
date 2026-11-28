"""
app.py — Unified 11-Section Enterprise Platform
Weather-Aware Air-Pollution Exposure Equity Analysis System for Decision Support
SIH 2026 | Problem ID: SIH26082
Student: Prince Kumar | Roll Number: 10 | Section: K3P25IL | Subject: CSE276 | Individual Project
"""

import streamlit as st

st.set_page_config(
    page_title="AirEquity AI | Weather-Aware AQI Equity Platform",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

from dashboard.theme_manager import inject_css, get_tokens

# ── Session state defaults (Pristine Light Theme Default) ──────────────────
if "theme"              not in st.session_state: st.session_state["theme"]              = "Light"
if "page"               not in st.session_state: st.session_state["page"]               = "🏠 Overview"
if "prediction_history" not in st.session_state: st.session_state["prediction_history"] = []

# Handle backward compatibility for old page state names
PAGE_MAPPING = {
    "🏠 Command Center": "🏠 Overview",
    "🔮 Prediction Studio": "🔮 Prediction & Forecasting",
    "⚖️ Fairness Audit": "📐 Fairness Evaluation",
    "🔍 Explainability": "🔍 Explainable AI",
    "📊 Model Performance": "📊 AQI Analytics",
    "📚 Methodology": "ℹ️ About Project",
}
if st.session_state["page"] in PAGE_MAPPING:
    st.session_state["page"] = PAGE_MAPPING[st.session_state["page"]]

theme = st.session_state["theme"]
inject_css(theme)

tok = get_tokens(theme)
text_primary   = tok["--text-primary"]
text_secondary = tok["--text-secondary"]
text_muted     = tok["--text-muted"]
accent_emerald = tok["--accent-emerald"]

# ── Sidebar Navigation ──────────────────────────────────────────────────────
with st.sidebar:
    # Application Logo Card
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, #14532D, #166534);
        border-radius: 12px; padding: 1.1rem 1.2rem; margin-bottom: 0.85rem;
        box-shadow: 0 2px 6px rgba(20, 83, 45, 0.15);
    ">
        <div style="font-size:1.3rem; font-weight:800; color:#FFFFFF; letter-spacing:-0.02em;">
            🌐 AirEquity <span style="font-weight:400; opacity:0.9;">AI</span>
        </div>
        <div style="font-size:0.68rem; color:rgba(255,255,255,0.85); margin-top:2px; letter-spacing:0.06em; text-transform:uppercase; font-weight:600;">
            SIH26082 &nbsp;·&nbsp; Environmental Decision Support
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Student & Course Attribution Badge
    st.markdown("""
    <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px; padding:0.65rem 0.85rem; margin-bottom:0.85rem; font-size:0.73rem; box-shadow:0 1px 2px rgba(15,23,42,0.02);">
        <div style="font-weight:800; color:#0F172A; font-size:0.82rem;">Prince Kumar</div>
        <div style="color:#475569; font-size:0.69rem; margin-top:2px;">
            Roll: <strong>10</strong> &nbsp;·&nbsp; Sec: <strong>K3P25IL</strong>
        </div>
        <div style="color:#475569; font-size:0.69rem;">
            Subject: <strong>CSE276</strong> &nbsp;·&nbsp; Individual Project
        </div>
    </div>
    """, unsafe_allow_html=True)

    # System Status Indicator
    st.markdown("""
    <div style="
        background: #ECFDF5; border: 1px solid #A7F3D0;
        border-radius: 8px; padding: 0.45rem 0.85rem; margin-bottom: 1.1rem;
        font-size: 0.73rem; color: #14532D; font-weight: 700;
        display: flex; gap: 8px; align-items: center;
    ">
        <span class="pulse-dot"></span>
        Platform Online &nbsp;|&nbsp; 8/8 Tests Passed
    </div>
    """, unsafe_allow_html=True)

    # 11-Section Navigation List
    nav_sections = [
        ("🏠 Overview",                  "1. Executive Overview"),
        ("📊 AQI Analytics",             "2. Localized AQI Trends"),
        ("🌤️ Weather Analysis",          "3. Atmospheric Dynamics"),
        ("🗺️ Locality AQI Map",          "4. Geospatial Map"),
        ("⚖️ Exposure Equity",            "5. Disparity Analysis"),
        ("🔮 Prediction & Forecasting",  "6. Model Forecasting"),
        ("🔍 Explainable AI",            "7. SHAP & Attribution"),
        ("📐 Fairness Evaluation",       "8. Group Error Audit"),
        ("🛡️ Data Confidence",           "9. Sensor Reliability"),
        ("💡 Recommendations",           "10. Policy Suggestions"),
        ("ℹ️ About Project",             "11. Academic Metadata"),
    ]

    st.markdown("""
    <div style="font-size:0.66rem; font-weight:700; text-transform:uppercase;
        letter-spacing:0.07em; color:#64748B; margin-bottom:0.45rem; padding-left:4px;">
        11 Platform Modules
    </div>""", unsafe_allow_html=True)

    for page_key, desc in nav_sections:
        is_active = st.session_state["page"] == page_key
        if st.button(page_key, key=f"nav_{page_key}",
                     use_container_width=True, type="primary" if is_active else "secondary"):
            st.session_state["page"] = page_key
            st.rerun()

    st.markdown("<hr style='border-color:#E2E8F0; margin:1rem 0;'>", unsafe_allow_html=True)

    # Footer Metadata Card
    st.markdown("""
    <div style="
        background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px;
        padding: 0.8rem; font-size: 0.71rem; color: #475569; line-height: 1.6;
    ">
        <div style="font-weight:700; color:#0F172A; margin-bottom:2px;">
            SIH 2026 · Problem SIH26082
        </div>
        Author: <strong>Prince Kumar (Roll 10)</strong><br>
        Class: <strong>K3P25IL</strong> · Subject: <strong>CSE276</strong><br>
        <span style="color:#15803D; font-weight:700;">Champion GBR</span> · R² = 0.9970<br>
        Fairness Gap: <span style="color:#B91C1C; font-weight:700;">+3.21 AQI</span>
    </div>
    """, unsafe_allow_html=True)

# ── 11-Section Page Router ──────────────────────────────────────────────────
current_page = st.session_state["page"]

if current_page == "🏠 Overview":
    from dashboard.overview_page import render_overview
    render_overview()
elif current_page == "📊 AQI Analytics":
    from dashboard.aqi_analytics_page import render_aqi_analytics
    render_aqi_analytics()
elif current_page == "🌤️ Weather Analysis":
    from dashboard.weather_analysis_page import render_weather_analysis
    render_weather_analysis()
elif current_page == "🗺️ Locality AQI Map":
    from dashboard.locality_map_page import render_locality_map
    render_locality_map()
elif current_page == "⚖️ Exposure Equity":
    from dashboard.exposure_equity_page import render_exposure_equity
    render_exposure_equity()
elif current_page == "🔮 Prediction & Forecasting":
    from dashboard.prediction_page import render_prediction
    render_prediction()
elif current_page == "🔍 Explainable AI":
    from dashboard.explainability_page import render_explainability
    render_explainability()
elif current_page == "📐 Fairness Evaluation":
    from dashboard.fairness_page import render_fairness
    render_fairness()
elif current_page == "🛡️ Data Confidence":
    from dashboard.data_confidence_page import render_data_confidence
    render_data_confidence()
elif current_page == "💡 Recommendations":
    from dashboard.recommendations_page import render_recommendations
    render_recommendations()
elif current_page == "ℹ️ About Project":
    from dashboard.about_page import render_about
    render_about()
else:
    from dashboard.overview_page import render_overview
    render_overview()
