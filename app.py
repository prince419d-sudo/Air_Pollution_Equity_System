"""
app.py — Unified Scrollable Enterprise Website Platform
Weather-Aware Air-Pollution Exposure Equity Analysis System for Decision Support
Smart India Hackathon 2026 | Problem ID: SIH26082
Student: Prince Kumar | Roll Number: 10 | Section: K3P25IL | Subject: CSE276 | Individual Project
"""

import streamlit as st

# Configure wide layout with collapsed sidebar for a true modern website experience
st.set_page_config(
    page_title="AirEquity AI — Weather-Aware Exposure Equity Platform",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from dashboard.theme_manager import inject_css, render_sticky_top_navbar, get_tokens
from dashboard.overview_page import render_overview
from dashboard.aqi_analytics_page import render_aqi_analytics
from dashboard.weather_analysis_page import render_weather_analysis
from dashboard.locality_map_page import render_locality_map
from dashboard.exposure_equity_page import render_exposure_equity
from dashboard.prediction_page import render_prediction
from dashboard.explainability_page import render_explainability
from dashboard.fairness_page import render_fairness
from dashboard.data_confidence_page import render_data_confidence
from dashboard.recommendations_page import render_recommendations
from dashboard.about_page import render_about

# Initialize Session State
if "theme" not in st.session_state:
    st.session_state["theme"] = "Light"
if "prediction_history" not in st.session_state:
    st.session_state["prediction_history"] = []

# Inject High-Contrast Emerald & Slate CSS (hides sidebar, enables smooth scrolling)
inject_css("Light")

# Render Sticky Top Navigation Bar
render_sticky_top_navbar()

# ── Main Content Container ──────────────────────────────────────────────────
# Section 1: Overview
st.markdown('<div id="overview" class="section-anchor"></div>', unsafe_allow_html=True)
render_overview()

st.markdown('<div style="height: 1.2rem;"></div>', unsafe_allow_html=True)

# Section 2: AQI Analytics
st.markdown('<div id="analytics" class="section-anchor"></div>', unsafe_allow_html=True)
render_aqi_analytics()

st.markdown('<div style="height: 1.2rem;"></div>', unsafe_allow_html=True)

# Section 3: Weather Analysis
st.markdown('<div id="weather" class="section-anchor"></div>', unsafe_allow_html=True)
render_weather_analysis()

st.markdown('<div style="height: 1.2rem;"></div>', unsafe_allow_html=True)

# Section 4: Locality AQI Map
st.markdown('<div id="map" class="section-anchor"></div>', unsafe_allow_html=True)
render_locality_map()

st.markdown('<div style="height: 1.2rem;"></div>', unsafe_allow_html=True)

# Section 5: Exposure Equity
st.markdown('<div id="equity" class="section-anchor"></div>', unsafe_allow_html=True)
render_exposure_equity()

st.markdown('<div style="height: 1.2rem;"></div>', unsafe_allow_html=True)

# Section 6: Prediction & Forecasting
st.markdown('<div id="predict" class="section-anchor"></div>', unsafe_allow_html=True)
render_prediction()

st.markdown('<div style="height: 1.2rem;"></div>', unsafe_allow_html=True)

# Section 7: Explainable AI
st.markdown('<div id="xai" class="section-anchor"></div>', unsafe_allow_html=True)
render_explainability()

st.markdown('<div style="height: 1.2rem;"></div>', unsafe_allow_html=True)

# Section 8: Fairness Evaluation
st.markdown('<div id="fairness" class="section-anchor"></div>', unsafe_allow_html=True)
render_fairness()

st.markdown('<div style="height: 1.2rem;"></div>', unsafe_allow_html=True)

# Section 9: Data Confidence
st.markdown('<div id="confidence" class="section-anchor"></div>', unsafe_allow_html=True)
render_data_confidence()

st.markdown('<div style="height: 1.2rem;"></div>', unsafe_allow_html=True)

# Section 10: Recommendations
st.markdown('<div id="recommendations" class="section-anchor"></div>', unsafe_allow_html=True)
render_recommendations()

st.markdown('<div style="height: 1.2rem;"></div>', unsafe_allow_html=True)

# Section 11: About Project & Academic Metadata
st.markdown('<div id="about" class="section-anchor"></div>', unsafe_allow_html=True)
render_about()

# ── Modern Website Footer ───────────────────────────────────────────────────
st.markdown("""
<footer style="margin-top: 3.5rem; padding: 2.2rem 1rem 3rem 1rem; border-top: 1px solid #E2E8F0; text-align: center; color: #64748B; font-size: 0.8rem; line-height: 1.7;">
    <div style="font-weight: 800; color: #0F172A; font-size: 0.95rem; margin-bottom: 4px; letter-spacing: -0.01em;">
        Weather-Aware Air-Pollution Exposure Equity Analysis System for Decision Support
    </div>
    <div>
        Academic Submission by <strong>Prince Kumar</strong> · Roll Number: <strong>10</strong> · Section: <strong>K3P25IL</strong> · Subject: <strong>CSE276 (AI Foundations)</strong> · Individual Project
    </div>
    <div style="margin-top: 4px;">
        Smart India Hackathon 2026 (<span style="color:#059669; font-weight:700;">Problem ID: SIH26082</span>) · Verified GBR Champion Model (R² = 0.9970) · MapLibre &amp; Scikit-Learn
    </div>
</footer>
""", unsafe_allow_html=True)
