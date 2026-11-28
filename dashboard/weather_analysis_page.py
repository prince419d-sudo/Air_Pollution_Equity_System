"""
weather_analysis_page.py — Meteorological Interactions with Air Quality
Weather-Aware Air-Pollution Exposure Equity Analysis System
SIH 2026 | Problem ID: SIH26082 | Student: Prince Kumar (Roll 10, Sec K3P25IL)
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from dashboard.data_loader import load_all_data
from dashboard.theme_manager import (
    get_tokens, section_header, apply_plotly_theme, add_polyfit_trendline,
)

def render_weather_analysis():
    theme = st.session_state.get("theme", "Light")
    t = get_tokens(theme)

    try:
        df, _, _, _, _ = load_all_data()
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return

    # ── Header Banner ────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="hero-banner">
        <div style="position:relative; z-index:1;">
            <div style="font-size:0.7rem; font-weight:700; text-transform:uppercase; letter-spacing:0.06em; color:#166534; margin-bottom:0.35rem;">
                Atmospheric Dynamics Module · Section 3
            </div>
            <h1 style="margin:0; font-size:1.75rem !important; color:#0F172A;">
                🌤️ Weather &amp; Meteorological Dynamics
            </h1>
            <p style="margin:0.5rem 0 0; font-size:0.88rem; color:#475569;">
                Empirical investigation into how temperature, humidity, wind vectors, and precipitation govern boundary-layer dilution, stagnation, and wet scavenging.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Atmospheric KPI Indicators ───────────────────────────────────────────
    section_header("🌬️", "Atmospheric Dispersion Indicators", "Derived meteorological parameters impacting urban ventilation")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        v_mean = df["ventilation_index"].mean()
        st.markdown(f"""
        <div class="stat-card">
            <div class="sc-label">Mean Ventilation Index</div>
            <div class="sc-val" style="color:#166534;">{v_mean:.1f}</div>
            <div class="sc-delta">m²/s (Dilution Capacity)</div>
        </div>
        """, unsafe_allow_html=True)

    with k2:
        thi_mean = df["temp_humidity_index"].mean()
        st.markdown(f"""
        <div class="stat-card">
            <div class="sc-label">Mean Temp-Humidity Index</div>
            <div class="sc-val" style="color:#B45309;">{thi_mean:.1f}</div>
            <div class="sc-delta">Thermal Comfort proxy</div>
        </div>
        """, unsafe_allow_html=True)

    with k3:
        scav_mean = df["rain_scavenging_factor"].mean()
        st.markdown(f"""
        <div class="stat-card">
            <div class="sc-label">Mean Scavenging Factor</div>
            <div class="sc-val" style="color:#15803D;">{scav_mean:.2f}</div>
            <div class="sc-delta">e^(-rain/8) Washout</div>
        </div>
        """, unsafe_allow_html=True)

    with k4:
        w_mean = df["wind_speed_mps"].mean()
        st.markdown(f"""
        <div class="stat-card">
            <div class="sc-label">Average Wind Speed</div>
            <div class="sc-val" style="color:#0F766E;">{w_mean:.2f}</div>
            <div class="sc-delta">m/s Surface Anemometer</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Scatter Matrix: Weather vs AQI ───────────────────────────────────────
    col_w1, col_w2 = st.columns(2, gap="large")

    with col_w1:
        section_header("🌡️", "Temperature vs. AQI", "Photochemical secondary production vs. boundary layer mixing")
        sample_df = df.sample(min(800, len(df)), random_state=42).copy()
        
        fig_temp = px.scatter(
            sample_df,
            x="temperature_c",
            y="aqi",
            color="monitoring_density_category",
            color_discrete_map={"High": "#15803D", "Medium": "#B45309", "Low": "#B91C1C"},
            labels={"temperature_c": "Temperature (°C)", "aqi": "AQI"},
            opacity=0.75,
        )
        # Safely overlay numpy polyfit trendline without statsmodels
        add_polyfit_trendline(fig_temp, sample_df["temperature_c"], sample_df["aqi"], color="#0F172A", name="OLS Trend")
        apply_plotly_theme(fig_temp, theme)
        fig_temp.update_layout(height=360, margin=dict(l=40, r=20, t=20, b=40))
        st.plotly_chart(fig_temp, use_container_width=True)

    with col_w2:
        section_header("💧", "Relative Humidity vs. AQI", "Moisture-induced particle hygroscopic growth and stagnation")
        fig_hum = px.scatter(
            sample_df,
            x="relative_humidity_pct",
            y="aqi",
            color="monitoring_density_category",
            color_discrete_map={"High": "#15803D", "Medium": "#B45309", "Low": "#B91C1C"},
            labels={"relative_humidity_pct": "Relative Humidity (%)", "aqi": "AQI"},
            opacity=0.75,
        )
        # Safely overlay numpy polyfit trendline without statsmodels
        add_polyfit_trendline(fig_hum, sample_df["relative_humidity_pct"], sample_df["aqi"], color="#0F172A", name="OLS Trend")
        apply_plotly_theme(fig_hum, theme)
        fig_hum.update_layout(height=360, margin=dict(l=40, r=20, t=20, b=40))
        st.plotly_chart(fig_hum, use_container_width=True)

    # ── Wind & Rainfall Analysis ─────────────────────────────────────────────
    col_r1, col_r2 = st.columns(2, gap="large")

    with col_r1:
        section_header("🌬️", "Ventilation Index vs. AQI", "Empirical confirmation of atmospheric dilution capacity")
        fig_vent = px.scatter(
            sample_df,
            x="ventilation_index",
            y="aqi",
            color="pm2_5_ugm3",
            color_continuous_scale="Greens",
            labels={"ventilation_index": "Ventilation Index (m²/s)", "aqi": "AQI", "pm2_5_ugm3": "PM2.5"},
            opacity=0.8,
        )
        add_polyfit_trendline(fig_vent, sample_df["ventilation_index"], sample_df["aqi"], color="#0F172A", name="Dilution Slope")
        apply_plotly_theme(fig_vent, theme)
        fig_vent.update_layout(height=360, margin=dict(l=40, r=20, t=20, b=40))
        st.plotly_chart(fig_vent, use_container_width=True)

    with col_r2:
        section_header("🌧️", "Rainfall Scavenging Effect", "Wet deposition particle washout curve")
        df["rain_bin"] = pd.cut(df["rainfall_mm"], bins=[-0.1, 0, 5, 15, 30, 60], labels=["0 mm", "0-5 mm", "5-15 mm", "15-30 mm", ">30 mm"])
        rain_agg = df.groupby("rain_bin", observed=False)["aqi"].agg(["mean", "std", "count"]).reset_index()

        fig_rain = go.Figure(go.Bar(
            x=rain_agg["rain_bin"],
            y=rain_agg["mean"],
            marker_color=["#B91C1C", "#C2410C", "#B45309", "#0F766E", "#15803D"],
            text=[f"{v:.1f} AQI" for v in rain_agg["mean"]],
            textposition="outside",
            error_y=dict(type="data", array=rain_agg["std"] / np.sqrt(rain_agg["count"])),
        ))
        apply_plotly_theme(fig_rain, theme)
        fig_rain.update_layout(
            height=360,
            yaxis_title="Mean AQI",
            xaxis_title="Rainfall Intensity Category",
            margin=dict(l=40, r=20, t=20, b=40),
        )
        st.plotly_chart(fig_rain, use_container_width=True)
