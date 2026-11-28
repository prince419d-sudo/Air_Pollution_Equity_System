"""
exposure_equity_page.py — Spatial Pollution Exposure Equity & Disparity Analysis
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
    get_tokens, section_header, apply_plotly_theme, hex_to_rgba,
)

def render_exposure_equity():
    theme = st.session_state.get("theme", "Light")
    t = get_tokens(theme)

    try:
        df, _, _, fairness_metrics, _ = load_all_data()
    except Exception as e:
        st.error(f"Error loading equity data: {e}")
        return

    # ── Header Banner ────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="hero-banner">
        <div style="position:relative; z-index:1;">
            <div style="font-size:0.7rem; font-weight:700; text-transform:uppercase; letter-spacing:0.12em; color:#2563EB; margin-bottom:0.35rem;">
                Environmental Justice Analysis · Section 5
            </div>
            <h1 style="margin:0; font-size:1.75rem !important; color:#172B4D;">
                ⚖️ Pollution Exposure Equity Analysis
            </h1>
            <p style="margin:0.5rem 0 0; font-size:0.88rem; color:#64748B;">
                Quantifying the uneven distribution of air pollution exposure burdens across geographic localities and monitoring-density tiers.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Exposure Disparity Metrics ────────────────────────────────────────────
    tier_means = df.groupby("monitoring_density_category")["aqi"].mean()
    high_aqi = tier_means.get("High", 120.0)
    low_aqi = tier_means.get("Low", 155.0)
    exposure_ratio = low_aqi / max(1.0, high_aqi)

    section_header("📊", "Exposure Burden Disparity Indicators", "Calculated from monitored ground telemetry")
    e1, e2, e3, e4 = st.columns(4)
    with e1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="sc-label">Exposure Burden Ratio</div>
            <div class="sc-val" style="color:#DC2626;">{exposure_ratio:.2f}x</div>
            <div class="sc-delta">Low vs High Density Areas</div>
        </div>
        """, unsafe_allow_html=True)

    with e2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="sc-label">Low-Density Mean AQI</div>
            <div class="sc-val" style="color:#F59E0B;">{low_aqi:.1f}</div>
            <div class="sc-delta">Peri-Urban Fringe Burden</div>
        </div>
        """, unsafe_allow_html=True)

    with e3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="sc-label">High-Density Mean AQI</div>
            <div class="sc-val" style="color:#16A34A;">{high_aqi:.1f}</div>
            <div class="sc-delta">Urban Central Core</div>
        </div>
        """, unsafe_allow_html=True)

    with e4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="sc-label">Exposure Gap</div>
            <div class="sc-val" style="color:#2563EB;">+{low_aqi - high_aqi:.1f}</div>
            <div class="sc-delta">Excess AQI burden (pts)</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Visualizing Exposure Inequalities ────────────────────────────────────
    col1, col2 = st.columns(2, gap="large")

    with col1:
        section_header("📈", "Cumulative Exposure Lorenz Curve", "Inequality in pollution burden distribution")
        sorted_aqi = np.sort(df["aqi"].values)
        cum_aqi = np.cumsum(sorted_aqi) / np.sum(sorted_aqi)
        cum_pop = np.linspace(0, 1, len(sorted_aqi))

        # Approximate Gini
        gini = 1 - 2 * np.trapezoid(cum_aqi, cum_pop)

        fig_lorenz = go.Figure()
        fig_lorenz.add_trace(go.Scatter(
            x=cum_pop, y=cum_pop,
            mode="lines",
            line=dict(dash="dash", color="#94A3B8"),
            name="Perfect Equality",
        ))
        fig_lorenz.add_trace(go.Scatter(
            x=cum_pop, y=cum_aqi,
            mode="lines",
            line=dict(color="#2563EB", width=2.5),
            fill="tonexty",
            fillcolor="rgba(37,99,235,0.08)",
            name=f"Observed Exposure (Gini: {gini:.3f})",
        ))
        apply_plotly_theme(fig_lorenz, theme)
        fig_lorenz.update_layout(
            height=360,
            xaxis_title="Cumulative Proportion of Localities",
            yaxis_title="Cumulative Proportion of Pollution Burden",
            margin=dict(l=40, r=20, t=20, b=40),
            legend=dict(bgcolor="#FFFFFF", bordercolor="#E2E8F0", borderwidth=1),
        )
        st.plotly_chart(fig_lorenz, use_container_width=True)

    with col2:
        section_header("🏙️", "Mean Exposure by Monitoring Tier", "Comparison of PM2.5, PM10, and AQI across tiers")
        tier_stats = df.groupby("monitoring_density_category")[["aqi", "pm2_5_ugm3", "pm10_ugm3"]].mean().reset_index()

        fig_bars = go.Figure()
        fig_bars.add_trace(go.Bar(
            name="Mean AQI",
            x=tier_stats["monitoring_density_category"],
            y=tier_stats["aqi"],
            marker_color="#2563EB",
            text=tier_stats["aqi"].round(1),
            textposition="outside",
        ))
        fig_bars.add_trace(go.Bar(
            name="PM2.5 (μg/m³)",
            x=tier_stats["monitoring_density_category"],
            y=tier_stats["pm2_5_ugm3"],
            marker_color="#60A5FA",
            text=tier_stats["pm2_5_ugm3"].round(1),
            textposition="outside",
        ))
        fig_bars.add_trace(go.Bar(
            name="PM10 (μg/m³)",
            x=tier_stats["monitoring_density_category"],
            y=tier_stats["pm10_ugm3"],
            marker_color="#F59E0B",
            text=tier_stats["pm10_ugm3"].round(1),
            textposition="outside",
        ))
        apply_plotly_theme(fig_bars, theme)
        fig_bars.update_layout(
            barmode="group",
            height=360,
            yaxis_title="Concentration / Index Value",
            xaxis_title="Monitoring Density Tier",
            margin=dict(l=40, r=20, t=20, b=40),
            legend=dict(bgcolor="#FFFFFF", bordercolor="#E2E8F0", borderwidth=1),
        )
        st.plotly_chart(fig_bars, use_container_width=True)

    # ── Locality Exposure Disparity Table ─────────────────────────────────────
    section_header("📋", "Locality Exposure Disparity Index", "Benchmarked against city median AQI")
    
    city_med = df["aqi"].median()
    loc_disp = (df.groupby(["locality", "monitoring_density_category"])
                  .agg(
                      Mean_AQI=("aqi", "mean"),
                      Peak_AQI=("aqi", "max"),
                      Station_Density=("station_density_per_sqkm", "mean")
                  )
                  .reset_index())

    loc_disp["Disparity_vs_City_Median"] = (loc_disp["Mean_AQI"] - city_med).round(1)
    loc_disp["Relative_Ratio"] = (loc_disp["Mean_AQI"] / city_med).round(2)
    loc_disp["Mean_AQI"] = loc_disp["Mean_AQI"].round(1)
    loc_disp["Station_Density"] = loc_disp["Station_Density"].round(2)

    loc_disp = loc_disp.rename(columns={
        "locality": "Locality",
        "monitoring_density_category": "Tier",
        "Mean_AQI": "Mean AQI",
        "Peak_AQI": "Peak AQI",
        "Station_Density": "Stations/km²",
        "Disparity_vs_City_Median": "Disparity (AQI pts)",
        "Relative_Ratio": "Exposure Ratio"
    }).sort_values("Mean AQI", ascending=False)

    st.dataframe(loc_disp, use_container_width=True, hide_index=True)
