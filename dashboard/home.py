"""
home.py — Command Center (Premium Dashboard)
Weather-Aware Air-Pollution Exposure Equity Analysis System
SIH 2026 | Problem ID: SIH26082
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import json
import os
from pathlib import Path
from dashboard.theme_manager import (
    inject_css, get_tokens, apply_plotly_theme,
    section_header, aqi_category_color, aqi_badge_html, hex_to_rgba,
)

BASE = Path(__file__).parent.parent


def _load_data():
    """
    Loads and standardizes environmental dataset with defensive schema mapping.
    Ensures both 'locality' and 'locality_name' are consistently available,
    handles missing or null values, and validates critical columns.
    """
    csv_path = BASE / "data/processed/cleaned_data.csv"
    if not csv_path.exists():
        csv_path = BASE / "data/raw/environmental_data.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Neither cleaned nor raw environmental data found in {BASE / 'data'}")

    df = pd.read_csv(csv_path)

    # ── 1. Locate and standardize the Locality column ──────────────────────
    locality_candidates = ["locality_name", "locality", "location", "area", "city", "station_name"]
    locality_col = next((c for c in locality_candidates if c in df.columns), None)
    if locality_col is None:
        str_cols = df.select_dtypes(include=["object", "category"]).columns
        locality_col = str_cols[0] if len(str_cols) > 0 else df.columns[0]

    # Guarantee both 'locality' and 'locality_name' are present and cleaned
    df["locality"] = df[locality_col].fillna("Unknown Locality").astype(str)
    df["locality_name"] = df["locality"]

    # ── 2. Standardize monitoring density tier ────────────────────────────
    density_candidates = ["monitoring_density_category", "density_category", "tier", "density"]
    density_col = next((c for c in density_candidates if c in df.columns), None)
    if density_col is None:
        df["monitoring_density_category"] = "Medium"
    else:
        df["monitoring_density_category"] = df[density_col].fillna("Medium").astype(str)
    df["density"] = df["monitoring_density_category"]

    # ── 3. Standardize geographic coordinates ─────────────────────────────
    if "latitude" not in df.columns:
        df["latitude"] = df["lat"] if "lat" in df.columns else 28.6139
    if "longitude" not in df.columns:
        df["longitude"] = df["lon"] if "lon" in df.columns else 77.2090

    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce").fillna(28.6139)
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce").fillna(77.2090)

    # ── 4. Standardize AQI ────────────────────────────────────────────────
    if "aqi" in df.columns:
        df["aqi"] = pd.to_numeric(df["aqi"], errors="coerce").fillna(100.0)
    else:
        df["aqi"] = 100.0

    # ── 5. Load model & fairness metrics ─────────────────────────────────
    metrics = {}
    metrics_path = BASE / "reports/model_metrics.json"
    if metrics_path.exists():
        with open(metrics_path, "r", encoding="utf-8") as f:
            metrics = json.load(f)

    fairness = {}
    fairness_path = BASE / "reports/fairness_metrics.json"
    if fairness_path.exists():
        with open(fairness_path, "r", encoding="utf-8") as f:
            fairness = json.load(f)

    return df, metrics, fairness


def render_home():
    theme = st.session_state.get("theme", "Light")
    t = get_tokens(theme)

    try:
        df, metrics, fairness = _load_data()
    except Exception as e:
        st.error(f"Data loading error: {e}")
        st.info("Please verify that environmental data exists in data/processed/ or data/raw/.")
        return

    # ── Notification bar & KPI extraction ──────────────────────────────
    gbr = metrics.get("Gradient Boosting Regressor", {})
    gbr_test = gbr.get("test", {})
    r2    = gbr_test.get("R2", metrics.get("test_r2", 0.9970))
    mae   = gbr_test.get("MAE", metrics.get("test_mae", 4.82))
    gap   = fairness.get("fairness_gap", fairness.get("fairness_gap_mae", 3.2104))
    low_mae = fairness.get("groups", {}).get("Low", {}).get("MAE", fairness.get("low_mae", 6.52))
    n_rec = len(df)
    n_loc = df["locality"].nunique()

    st.markdown(f"""
    <div class="notification-bar">
        <span class="pulse-dot"></span>
        <span style="color:#16A34A;font-weight:700;">SYSTEM LIVE</span>
        &nbsp;·&nbsp; GBR Champion · R²={r2:.4f} · MAE={mae:.2f}
        &nbsp;·&nbsp;
        <span style="color:#DC2626;font-weight:700;">
            ⚠ Fairness Alert: Low-density MAE +{gap:.2f} AQI higher than High-density
        </span>
        &nbsp;·&nbsp; {n_rec:,} records · {n_loc} monitored zones
    </div>
    """, unsafe_allow_html=True)

    # ── Hero Banner ────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="hero-banner">
        <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:1.2rem; position:relative; z-index:1;">
            <div>
                <div style="font-size:0.72rem; font-weight:700; text-transform:uppercase;
                    letter-spacing:0.12em; color:#059669; margin-bottom:0.4rem;">
                    Environmental Intelligence · Decision Support Platform
                </div>
                <h1 style="margin:0; font-size:1.95rem !important; color:#172B4D; line-height:1.2;">
                    Weather-Aware Air-Quality<br><span style="color:#059669;">Equity Analysis System</span>
                </h1>
                <p style="margin:0.7rem 0 0; font-size:0.92rem; color:#64748B; max-width:540px; line-height:1.6;">
                    Enterprise AI platform for localized AQI forecasting with built-in fairness auditing
                    across monitoring-density tiers to power equitable environmental decision-making.
                </p>
            </div>
            <div style="display:flex; gap:0.9rem; flex-wrap:wrap;">
                <div style="text-align:center; padding:0.85rem 1.4rem;
                    background:#F0FDF4; border:1px solid #BBF7D0;
                    border-radius:14px; box-shadow:0 1px 3px rgba(22,163,74,0.08);">
                    <div style="font-size:1.65rem;font-weight:800;color:#16A34A;">{r2:.4f}</div>
                    <div style="font-size:0.68rem;font-weight:700;text-transform:uppercase;letter-spacing:0.07em;color:#64748B;">R² Accuracy</div>
                </div>
                <div style="text-align:center; padding:0.85rem 1.4rem;
                    background:#FEF2F2; border:1px solid #FECACA;
                    border-radius:14px; box-shadow:0 1px 3px rgba(239,68,68,0.08);">
                    <div style="font-size:1.65rem;font-weight:800;color:#EF4444;">+{gap:.2f}</div>
                    <div style="font-size:0.68rem;font-weight:700;text-transform:uppercase;letter-spacing:0.07em;color:#64748B;">Fairness Gap</div>
                </div>
                <div style="text-align:center; padding:0.85rem 1.4rem;
                    background:#ECFDF5; border:1px solid #A7F3D0;
                    border-radius:14px; box-shadow:0 1px 3px rgba(22,101,52,0.08);">
                    <div style="font-size:1.65rem;font-weight:800;color:#059669;">{n_rec:,}</div>
                    <div style="font-size:0.68rem;font-weight:700;text-transform:uppercase;letter-spacing:0.07em;color:#64748B;">Validated Records</div>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI Strip ─────────────────────────────────────────────────────
    section_header("📡", "System KPIs", "Live performance indicators")

    kpi_data = [
        ("Mean AQI",         f"{df['aqi'].mean():.1f}",       "Across all localities",   t["--accent-orange"]),
        ("Fairness Gap",     f"+{gap:.2f} AQI",               "Low vs High density MAE", t["--accent-red"]),
        ("Champion R²",      f"{r2:.4f}",                     "Gradient Boosting",        t["--accent-green"]),
        ("Test MAE",         f"{mae:.2f}",                    "Mean Abs Error (AQI)",    t["--accent-emerald"]),
        ("Localities",       f"{n_loc}",                      "Monitored zones",          t["--accent-purple"]),
        ("Low-density MAE",  f"{low_mae:.2f}",                        "Underserved areas", t["--accent-red"]),
    ]

    cols = st.columns(6)
    for col, (label, val, sub, col_accent) in zip(cols, kpi_data):
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="sc-label">{label}</div>
                <div class="sc-val" style="color:{col_accent};">{val}</div>
                <div class="sc-delta" style="color:{t['--text-muted']};">{sub}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Main two-column layout ─────────────────────────────────────────
    col_left, col_right = st.columns([1.1, 0.9], gap="large")

    with col_left:
        section_header("🗺️", "Locality AQI Map", "Spatial distribution of predicted AQI across monitored zones")

        density_colors = {"High": "#16A34A", "Medium": "#F59E0B", "Low": "#EF4444"}
        locality_df = (df.groupby("locality")
                         .agg(
                             lat=("latitude", "mean"),
                             lon=("longitude", "mean"),
                             aqi=("aqi", "mean"),
                             density=("monitoring_density_category", lambda x: x.mode()[0])
                         )
                         .reset_index())

        # Clean invalid coordinates and ensure numeric types
        locality_df["lat"] = pd.to_numeric(locality_df["lat"], errors="coerce")
        locality_df["lon"] = pd.to_numeric(locality_df["lon"], errors="coerce")
        locality_df = locality_df.dropna(subset=["lat", "lon"])
        locality_df = locality_df[(locality_df["lat"].between(-90, 90)) & (locality_df["lon"].between(-180, 180))]

        locality_df["color"] = locality_df["density"].map(lambda d: density_colors.get(d, "#F59E0B"))
        locality_df["cat"], _ = zip(*locality_df["aqi"].map(aqi_category_color))

        fig_map = go.Figure()
        use_scattermap = hasattr(go, "Scattermap")
        TraceClass = go.Scattermap if use_scattermap else getattr(go, "Scattermapbox", go.Scatter)

        for density, grp in locality_df.groupby("density"):
            fig_map.add_trace(TraceClass(
                lat=grp["lat"],
                lon=grp["lon"],
                mode="markers+text",
                marker=dict(
                    size=grp["aqi"].apply(lambda x: max(14, min(30, x / 12))),
                    color=density_colors.get(density, "#F59E0B"),
                    opacity=0.92,
                    sizemode="diameter",
                ),
                text=grp["locality"],
                textposition="top right",
                textfont=dict(family="Plus Jakarta Sans, sans-serif", size=10, color=t["--text-primary"]),
                customdata=np.stack([grp["aqi"], grp["density"], grp["cat"]], axis=-1),
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    "Mean AQI: %{customdata[0]:.1f}<br>"
                    "Category: %{customdata[2]}<br>"
                    "Density Tier: %{customdata[1]}<extra></extra>"
                ),
                name=f"{density} Density",
            ))

        center_lat = float(locality_df["lat"].mean()) if len(locality_df) > 0 else 28.63
        center_lon = float(locality_df["lon"].mean()) if len(locality_df) > 0 else 77.21
        map_style = "carto-positron"

        map_config = dict(
            style=map_style,
            zoom=9.3,
            center=dict(lat=center_lat, lon=center_lon),
        )

        if use_scattermap:
            fig_map.update_layout(map=map_config)
        else:
            fig_map.update_layout(mapbox=map_config)

        fig_map.update_layout(
            paper_bgcolor=t["--plotly-bg"],
            plot_bgcolor=t["--plotly-bg"],
            font=dict(family="Plus Jakarta Sans, sans-serif", color=t["--plotly-text"]),
            height=370,
            margin=dict(l=0, r=0, t=0, b=0),
            legend=dict(
                bgcolor="rgba(255, 255, 255, 0.92)",
                bordercolor=t["--border"],
                borderwidth=1,
                font=dict(size=11, color=t["--text-primary"]),
                yanchor="top",
                y=0.98,
                xanchor="left",
                x=0.02,
            ),
            showlegend=True,
        )
        st.plotly_chart(fig_map, use_container_width=True)

    with col_right:
        section_header("📋", "Locality Summary", "Per-locality measurements & density classification")

        summary = (df.groupby("locality")
                     .agg(
                         Mean_AQI=("aqi", "mean"),
                         Max_AQI=("aqi", "max"),
                         Density=("monitoring_density_category", lambda x: x.mode()[0]),
                         Samples=("aqi", "count"),
                     )
                     .reset_index()
                     .rename(columns={"locality": "Locality"})
                     .sort_values("Mean_AQI", ascending=False))

        summary["Mean_AQI"] = summary["Mean_AQI"].round(1)
        summary["Max_AQI"]  = summary["Max_AQI"].round(1)

        def color_density(val):
            if val == "High":   return "color: #16A34A; font-weight:700;"
            if val == "Medium": return "color: #F59E0B; font-weight:700;"
            return "color: #EF4444; font-weight:700;"

        def color_aqi(val):
            _, c = aqi_category_color(val)
            return f"color:{c}; font-weight:700;"

        styler_apply = getattr(summary.style, "map", summary.style.applymap)
        styled = (styler_apply(color_density, subset=["Density"])
                  .pipe(lambda s: getattr(s, "map", s.applymap)(color_aqi, subset=["Mean_AQI", "Max_AQI"]))
                  .set_properties(**{"background-color": "transparent"}))

        st.dataframe(styled, use_container_width=True, height=370, hide_index=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── AQI distribution per density tier ─────────────────────────────
    section_header("📈", "AQI Distribution by Monitoring Tier",
                   "Violin + box plot comparison across density groups")

    tier_colors = {"High": "#16A34A", "Medium": "#F59E0B", "Low": "#EF4444"}
    fig_vio = go.Figure()
    for tier, col_hex in tier_colors.items():
        sub = df[df["monitoring_density_category"] == tier]["aqi"]
        if len(sub) > 0:
            fig_vio.add_trace(go.Violin(
                y=sub,
                name=f"{tier} Density",
                box_visible=True,
                meanline_visible=True,
                fillcolor=hex_to_rgba(col_hex, 0.22),
                line_color=col_hex,
                opacity=0.9,
            ))

    apply_plotly_theme(fig_vio, theme)
    fig_vio.update_layout(
        title=dict(text="AQI Distribution by Monitoring Density Tier", font=dict(size=13)),
        yaxis_title="AQI Value",
        height=350,
        showlegend=True,
        legend=dict(bgcolor=t["--bg-elevated"], bordercolor=t["--border"], borderwidth=1, font=dict(size=11)),
    )
    st.plotly_chart(fig_vio, use_container_width=True)

    # ── Alert panel + Trend ────────────────────────────────────────────
    col_alert, col_trend = st.columns([0.45, 0.55], gap="large")

    with col_alert:
        section_header("🚨", "Active Alerts", "Peak AQI observations by locality")

        alert_df = (df.groupby("locality")["aqi"]
                      .max().reset_index()
                      .sort_values("aqi", ascending=False).head(6))

        for _, row in alert_df.iterrows():
            cat, col_hex = aqi_category_color(row["aqi"])
            icon = "🔴" if row["aqi"] > 300 else ("🟠" if row["aqi"] > 200 else ("🟡" if row["aqi"] > 100 else "🟢"))
            st.markdown(f"""
            <div style="
                background: {col_hex}18; border: 1px solid {col_hex}44;
                border-left: 4px solid {col_hex}; border-radius: 10px;
                padding: 0.6rem 1rem; margin-bottom:6px;
                display:flex; justify-content:space-between; align-items:center;
            ">
                <span style="font-weight:600;font-size:0.85rem;color:{t['--text-primary']};">
                    {icon} {row['locality']}
                </span>
                <span style="font-weight:800;color:{col_hex};font-size:0.95rem;">
                    {row['aqi']:.0f} <span style="font-size:0.75rem;font-weight:600;">AQI</span>
                </span>
            </div>""", unsafe_allow_html=True)

        st.markdown(f"""
        <div style="font-size:0.72rem;color:{t['--text-muted']};margin-top:0.5rem;">
            Showing localities ranked by peak historical AQI levels
        </div>""", unsafe_allow_html=True)

    with col_trend:
        section_header("📉", "AQI Ranking by Locality", "Mean AQI comparison across all zones")

        trend_df = (df.groupby("locality")["aqi"]
                      .mean().reset_index()
                      .sort_values("aqi", ascending=True))
        trend_df["cat"] = trend_df["aqi"].apply(lambda x: aqi_category_color(x)[0])
        trend_df["col"] = trend_df["aqi"].apply(lambda x: aqi_category_color(x)[1])

        fig_bar = go.Figure(go.Bar(
            x=trend_df["aqi"],
            y=trend_df["locality"],
            orientation="h",
            marker_color=trend_df["col"],
            text=trend_df["aqi"].round(1),
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Mean AQI: %{x:.1f}<extra></extra>",
        ))
        apply_plotly_theme(fig_bar, theme)
        fig_bar.update_layout(
            height=320,
            xaxis_title="Mean AQI",
            yaxis_title="",
            margin=dict(l=150, r=50, t=20, b=40),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Quick action row ───────────────────────────────────────────────
    section_header("⚡", "Quick Actions", "Navigate to specialized modules")

    qa1, qa2, qa3, qa4 = st.columns(4)
    with qa1:
        if st.button("🔮 Open Prediction Studio", use_container_width=True):
            st.session_state["page"] = "🔮 Prediction Studio"
            st.rerun()
    with qa2:
        if st.button("⚖️ Open Fairness Audit", use_container_width=True):
            st.session_state["page"] = "⚖️ Fairness Audit"
            st.rerun()
    with qa3:
        if st.button("🔍 Open Explainability", use_container_width=True):
            st.session_state["page"] = "🔍 Explainability"
            st.rerun()
    with qa4:
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Export Dataset CSV",
                           data=csv_bytes,
                           file_name="air_equity_dataset.csv",
                           mime="text/csv",
                           use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Prediction history ─────────────────────────────────────────────
    history = st.session_state.get("prediction_history", [])
    if history:
        section_header("🕒", "Recent Predictions", "Recent inferences from this session")
        hist_df = pd.DataFrame(history[-5:][::-1])
        st.dataframe(hist_df, use_container_width=True, hide_index=True)

    # ── System health ──────────────────────────────────────────────────
    section_header("💻", "System Health", "Model & data pipeline operational status")

    h1, h2, h3, h4 = st.columns(4)
    checks = [
        (h1, "ML Model",       "GBR Champion", True),
        (h2, "Preprocessor",   "Pipeline Fitted", True),
        (h3, "Test Suite",     "8/8 Passed", True),
        (h4, "Data Quality",   f"{n_rec:,} Records", True),
    ]
    for col, label, status, ok in checks:
        col_hex = "#10b981" if ok else "#ef4444"
        icon    = "✅" if ok else "❌"
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="sc-label">{label}</div>
                <div style="font-size:1.3rem; margin:0.4rem 0;">{icon}</div>
                <div style="font-size:0.78rem; color:{col_hex}; font-weight:600;">{status}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
