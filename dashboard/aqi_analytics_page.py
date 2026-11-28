"""
aqi_analytics_page.py — Localized AQI & Multi-Pollutant Analytics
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
    get_tokens, section_header, aqi_category_color, apply_plotly_theme, hex_to_rgba,
)

def render_aqi_analytics():
    theme = st.session_state.get("theme", "Light")
    t = get_tokens(theme)

    try:
        df, _, _, _, _ = load_all_data()
    except Exception as e:
        st.error(f"Error loading dataset: {e}")
        return

    # ── Header Banner ────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="hero-banner">
        <div style="position:relative; z-index:1;">
            <div style="font-size:0.7rem; font-weight:700; text-transform:uppercase; letter-spacing:0.12em; color:#166534; margin-bottom:0.35rem;">
                Environmental Analytics Module · Section 2
            </div>
            <h1 style="margin:0; font-size:1.75rem !important; color:#172B4D;">
                📊 Localized AQI &amp; Pollutant Analytics
            </h1>
            <p style="margin:0.5rem 0 0; font-size:0.88rem; color:#64748B;">
                In-depth breakdown of air quality index trends, criteria pollutant distributions, and cross-locality concentration differentials.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Filter Controls ──────────────────────────────────────────────────────
    col_f1, col_f2 = st.columns([1, 2])
    with col_f1:
        tier_filter = st.multiselect(
            "Filter Monitoring Tier:",
            options=["High", "Medium", "Low"],
            default=["High", "Medium", "Low"],
            key="aqi_tier_filter",
        )
    with col_f2:
        localities = sorted(df["locality"].unique())
        selected_locs = st.multiselect(
            "Select Localities to Compare:",
            options=localities,
            default=localities[:6],
            key="aqi_loc_filter",
        )

    filtered_df = df[df["monitoring_density_category"].isin(tier_filter)]
    if selected_locs:
        comp_df = filtered_df[filtered_df["locality"].isin(selected_locs)]
    else:
        comp_df = filtered_df

    # ── KPI Row ──────────────────────────────────────────────────────────────
    section_header("📈", "Criteria Pollutant Summary", "Observed means and maximums across filtered zones")
    pollutants = [
        ("PM2.5 (μg/m³)", "pm2_5_ugm3", 60.0, "#166534"),
        ("PM10 (μg/m³)", "pm10_ugm3", 100.0, "#0F766E"),
        ("NO₂ (μg/m³)", "no2_ugm3", 80.0, "#F59E0B"),
        ("SO₂ (μg/m³)", "so2_ugm3", 80.0, "#7C3AED"),
        ("CO (mg/m³)", "co_mgm3", 4.0, "#16A34A"),
        ("O₃ (μg/m³)", "o3_ugm3", 100.0, "#15803D"),
    ]

    p_cols = st.columns(6)
    for col, (label, field, thresh, accent) in zip(p_cols, pollutants):
        if field in filtered_df.columns:
            m_val = filtered_df[field].mean()
            max_val = filtered_df[field].max()
            with col:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="sc-label">{label.split(' ')[0]}</div>
                    <div class="sc-val" style="color:{accent}; font-size:1.5rem;">{m_val:.1f}</div>
                    <div class="sc-delta">Max: {max_val:.1f}</div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Visual Analytics Row ─────────────────────────────────────────────────
    c1, c2 = st.columns(2, gap="large")

    with c1:
        section_header("📊", "Locality-Wise Mean AQI Ranking", "Mean AQI comparison with CPCB thresholds")
        loc_rank = (comp_df.groupby("locality")["aqi"]
                           .mean()
                           .reset_index()
                           .sort_values("aqi", ascending=True))
        
        loc_rank["cat_col"] = loc_rank["aqi"].apply(lambda x: aqi_category_color(x)[1])

        fig_rank = go.Figure(go.Bar(
            x=loc_rank["aqi"],
            y=loc_rank["locality"],
            orientation="h",
            marker_color=loc_rank["cat_col"],
            text=loc_rank["aqi"].round(1),
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Mean AQI: %{x:.1f}<extra></extra>",
        ))
        apply_plotly_theme(fig_rank, theme)
        fig_rank.update_layout(
            height=380,
            xaxis_title="Mean AQI",
            yaxis_title="",
            margin=dict(l=140, r=40, t=20, b=40),
        )
        st.plotly_chart(fig_rank, use_container_width=True)

    with c2:
        section_header("🎻", "Pollutant Distributions Across Tiers", "Violin spread of dominant driver (PM2.5)")
        tier_cols = {"High": "#16A34A", "Medium": "#F59E0B", "Low": "#DC2626"}
        fig_vio = go.Figure()
        for tier, col_hex in tier_cols.items():
            sub = filtered_df[filtered_df["monitoring_density_category"] == tier]["pm2_5_ugm3"]
            if len(sub) > 0:
                fig_vio.add_trace(go.Violin(
                    y=sub,
                    name=f"{tier} Density",
                    box_visible=True,
                    meanline_visible=True,
                    fillcolor=hex_to_rgba(col_hex, 0.25),
                    line_color=col_hex,
                    opacity=0.9,
                ))
        apply_plotly_theme(fig_vio, theme)
        fig_vio.update_layout(
            height=380,
            yaxis_title="PM2.5 (μg/m³)",
            legend=dict(bgcolor="#FFFFFF", bordercolor="#E2E8F0", borderwidth=1),
            margin=dict(l=50, r=20, t=20, b=40),
        )
        st.plotly_chart(fig_vio, use_container_width=True)

    # ── Pollutant Correlation Matrix ─────────────────────────────────────────
    section_header("🔗", "Pollutant & Atmospheric Correlations with AQI", "Pearson correlation coefficients")
    
    corr_cols = [
        "aqi", "pm2_5_ugm3", "pm10_ugm3", "no2_ugm3", "so2_ugm3", "co_mgm3", "o3_ugm3",
        "temperature_c", "relative_humidity_pct", "wind_speed_mps", "rainfall_mm",
        "ventilation_index", "combustion_pollutant_sum"
    ]
    avail_cols = [c for c in corr_cols if c in df.columns]
    corr_matrix = df[avail_cols].corr().round(2)

    fig_corr = px.imshow(
        corr_matrix,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="Greens",
        title="Multi-Feature Pearson Correlation Heatmap",
    )
    apply_plotly_theme(fig_corr, theme)
    fig_corr.update_layout(height=420, margin=dict(l=50, r=50, t=50, b=50))
    st.plotly_chart(fig_corr, use_container_width=True)
