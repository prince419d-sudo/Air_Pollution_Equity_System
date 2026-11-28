"""
app.py — Dynamic Multi-View Environmental Intelligence Platform
Weather-Aware Air-Pollution Exposure Equity Analysis System for Decision Support
"""

import streamlit as st
import pandas as pd
from pathlib import Path

# Configure wide layout with collapsed sidebar for a true modern web application
st.set_page_config(
    page_title="AirEquity AI — Weather-Aware Exposure Equity Platform",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from dashboard.theme_manager import inject_css, render_sticky_top_navbar, get_tokens
from dashboard.data_loader import load_all_data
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
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Overview"
if "prediction_history" not in st.session_state:
    st.session_state["prediction_history"] = []

# Inject High-Contrast Nordic Slate & Botanical Emerald CSS
inject_css("Light")

# Render Dynamic Top Navigation Bar
active_nav = render_sticky_top_navbar(st.session_state.get("active_page", "Overview"))
st.session_state["active_page"] = active_nav

# Load Data for Global Filter Bar
try:
    df_raw, test_eval_df, model_metrics, fairness_metrics, metadata = load_all_data()
    all_localities = sorted(df_raw["locality"].unique().tolist())
except Exception as e:
    df_raw = pd.DataFrame()
    all_localities = []

# ── Global Live Filter Bar ──────────────────────────────────────────────────
st.markdown('<div class="global-filter-bar">', unsafe_allow_html=True)
gf_col1, gf_col2, gf_col3, gf_col4 = st.columns([1.3, 1.1, 1.0, 0.8])

with gf_col1:
    loc_options = ["All Monitored Localities"] + all_localities
    selected_loc = st.selectbox(
        "📍 Geographic Focus (Locality)",
        options=loc_options,
        index=0,
        key="global_locality_filter",
        help="Filters environmental data, charts, and exposure evaluation in real-time."
    )

with gf_col2:
    tier_options = ["All Tiers", "High Density", "Medium Density", "Low Density"]
    selected_tier = st.selectbox(
        "📶 Monitoring Density Tier",
        options=tier_options,
        index=0,
        key="global_tier_filter",
        help="Evaluates official reference vs data-sparse monitoring communities."
    )

with gf_col3:
    time_horizon = st.selectbox(
        "⏱️ Observation Horizon",
        options=["Complete Dataset (3,000 hrs)", "Peak Winter Stagnation", "Recent Monitoring Cycle"],
        index=0,
        key="global_time_horizon",
        help="Selects sample depth across the Phagwara–Jalandhar–LPU regional corridor."
    )

with gf_col4:
    # Quick live status pill & count
    matching_count = len(df_raw) if not df_raw.empty else 0
    if selected_loc != "All Monitored Localities" and not df_raw.empty:
        matching_count = len(df_raw[df_raw["locality"] == selected_loc])
    if selected_tier != "All Tiers" and not df_raw.empty:
        tier_clean = selected_tier.replace(" Density", "")
        matching_count = len(df_raw[df_raw["monitoring_density_category"] == tier_clean]) if selected_loc == "All Monitored Localities" else len(df_raw[(df_raw["locality"] == selected_loc) & (df_raw["monitoring_density_category"] == tier_clean)])
    
    st.markdown(f"""
    <div style="padding-top:1.55rem; text-align:right;">
        <span style="display:inline-block; padding:4px 10px; background:#F1F5F9; border:1px solid #E2E8F0; border-radius:8px; font-size:0.75rem; font-weight:700; color:#0F172A;">
            📊 {matching_count:,} records
        </span>
    </div>
    """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ── Dynamic View Dispatcher ──────────────────────────────────────────────────
current_page = st.session_state["active_page"]

if current_page == "Overview":
    render_overview()
elif current_page == "AQI Analytics":
    render_aqi_analytics()
elif current_page == "Weather Analysis":
    render_weather_analysis()
elif current_page == "Locality AQI Map":
    render_locality_map()
elif current_page == "Exposure Equity":
    render_exposure_equity()
elif current_page == "Prediction Studio":
    render_prediction()
elif current_page == "Explainable AI":
    render_explainability()
elif current_page == "Fairness Evaluation":
    render_fairness()
elif current_page == "Data Confidence":
    render_data_confidence()
elif current_page == "Recommendations":
    render_recommendations()
elif current_page == "About Project":
    render_about()
else:
    render_overview()

# ── Modern Website Footer ───────────────────────────────────────────────────
st.markdown("""
<footer style="margin-top: 3.5rem; padding: 2.2rem 1rem 3rem 1rem; border-top: 1px solid #E2E8F0; text-align: center; color: #64748B; font-size: 0.8rem; line-height: 1.7;">
    <div style="font-weight: 800; color: #0F172A; font-size: 0.95rem; margin-bottom: 4px; letter-spacing: -0.01em;">
        Weather-Aware Air-Pollution Exposure Equity Analysis System for Decision Support
    </div>
    <div>
        Environmental Intelligence &amp; Spatial Disparity Analysis · Verified GBR Champion Model (R² = 0.9970)
    </div>
    <div style="margin-top: 4px; font-size: 0.76rem; color: #94A3B8;">
        Built with Scikit-Learn, Streamlit, Plotly &amp; MapLibre · Phagwara–Jalandhar–LPU Regional Corridor
    </div>
</footer>
""", unsafe_allow_html=True)
