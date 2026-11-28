"""
locality_map_page.py — Interactive Spatial Locality AQI Map
Weather-Aware Air-Pollution Exposure Equity Analysis System
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from dashboard.data_loader import load_all_data, get_filtered_dataset
from dashboard.theme_manager import (
    get_tokens, section_header, aqi_category_color, apply_plotly_theme,
)

def render_locality_map():
    theme = st.session_state.get("theme", "Light")
    t = get_tokens(theme)

    try:
        raw_df, _, _, _, _ = load_all_data()
        df = get_filtered_dataset(raw_df)
    except Exception as e:
        st.error(f"Error loading map data: {e}")
        return

    # ── Header Banner ────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="hero-banner">
        <div style="position:relative; z-index:1;">
            <div style="font-size:0.7rem; font-weight:700; text-transform:uppercase; letter-spacing:0.12em; color:#059669; margin-bottom:0.35rem;">
                Spatial Geospatial Intelligence · Section 4
            </div>
            <h1 style="margin:0; font-size:1.75rem !important; color:#172B4D;">
                🗺️ Interactive Locality AQI Map
            </h1>
            <p style="margin:0.5rem 0 0; font-size:0.88rem; color:#64748B;">
                High-resolution spatial distribution of localized air quality indices, monitoring station densities, and data confidence across monitored urban zones.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Map Filter Controls ──────────────────────────────────────────────────
    f1, f2, f3 = st.columns([1, 1, 1])
    with f1:
        sel_tiers = st.multiselect(
            "Filter Monitoring Tier:",
            options=["High", "Medium", "Low"],
            default=["High", "Medium", "Low"],
            key="map_tier_sel",
        )
    with f2:
        aqi_range = st.slider("Filter AQI Range:", 0, 500, (0, 500), key="map_aqi_range")
    with f3:
        map_style = st.selectbox("Map Base Style:", ["carto-positron", "open-street-map"], key="map_style_sel")

    # Aggregate locality metadata safely
    density_colors = {"High": "#16A34A", "Medium": "#F59E0B", "Low": "#DC2626"}
    
    # Calculate locality metrics
    loc_df = (df.groupby("locality")
                .agg(
                    lat=("latitude", "mean"),
                    lon=("longitude", "mean"),
                    aqi=("aqi", "mean"),
                    pm25=("pm2_5_ugm3", "mean"),
                    density=("monitoring_density_category", lambda x: x.mode()[0]),
                    station_density=("station_density_per_sqkm", "mean"),
                    samples=("aqi", "count")
                )
                .reset_index())

    # Ensure numeric coordinates & drop missing
    loc_df["lat"] = pd.to_numeric(loc_df["lat"], errors="coerce")
    loc_df["lon"] = pd.to_numeric(loc_df["lon"], errors="coerce")
    loc_df = loc_df.dropna(subset=["lat", "lon"])
    loc_df = loc_df[(loc_df["lat"].between(-90, 90)) & (loc_df["lon"].between(-180, 180))]

    # Apply filters
    filtered_loc = loc_df[
        (loc_df["density"].isin(sel_tiers)) &
        (loc_df["aqi"].between(aqi_range[0], aqi_range[1]))
    ].copy()

    # Calculate Data Confidence score for map tooltip
    def compute_conf_str(row):
        st_dens = row["station_density"]
        if st_dens >= 3.5:
            return "High (94.2%)"
        elif st_dens >= 1.5:
            return "Medium (82.5%)"
        else:
            return "Low (61.8%)"

    filtered_loc["data_conf"] = filtered_loc.apply(compute_conf_str, axis=1)
    filtered_loc["cat"] = filtered_loc["aqi"].apply(lambda x: aqi_category_color(x)[0])

    # ── Map & Table Layout ───────────────────────────────────────────────────
    col_map, col_table = st.columns([1.2, 0.8], gap="large")

    with col_map:
        section_header("📍", "Geospatial AQI & Density Map", "Marker size represents AQI magnitude; color reflects density tier")

        fig_map = go.Figure()
        use_scattermap = hasattr(go, "Scattermap")
        TraceClass = go.Scattermap if use_scattermap else getattr(go, "Scattermapbox", go.Scatter)

        if len(filtered_loc) > 0:
            for density, grp in filtered_loc.groupby("density"):
                fig_map.add_trace(TraceClass(
                    lat=grp["lat"],
                    lon=grp["lon"],
                    mode="markers+text",
                    marker=dict(
                        size=grp["aqi"].apply(lambda x: max(14, min(34, x / 11))),
                        color=density_colors.get(density, "#F59E0B"),
                        opacity=0.92,
                    ),
                    text=grp["locality"],
                    textposition="top right",
                    textfont=dict(family="Plus Jakarta Sans, sans-serif", size=10, color="#172B4D"),
                    customdata=np.stack([grp["aqi"], grp["station_density"], grp["cat"], grp["data_conf"]], axis=-1),
                    hovertemplate=(
                        "<b>%{text}</b><br>"
                        "Mean AQI: <b>%{customdata[0]:.1f}</b> (%{customdata[2]})<br>"
                        "Monitoring Density: <b>%{customdata[1]:.2f} st/km²</b><br>"
                        "Data Confidence: <b>%{customdata[3]}</b><extra></extra>"
                    ),
                    name=f"{density} Density",
                ))

            center_lat = float(filtered_loc["lat"].mean())
            center_lon = float(filtered_loc["lon"].mean())
        else:
            center_lat, center_lon = 31.2549, 75.7046

        map_config = dict(
            style=map_style,
            zoom=10.5,
            center=dict(lat=center_lat, lon=center_lon),
        )

        if use_scattermap:
            fig_map.update_layout(map=map_config)
        else:
            fig_map.update_layout(mapbox=map_config)

        fig_map.update_layout(
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(family="Plus Jakarta Sans, sans-serif", color="#172B4D"),
            height=440,
            margin=dict(l=0, r=0, t=0, b=0),
            legend=dict(
                bgcolor="rgba(255, 255, 255, 0.95)",
                bordercolor="#E2E8F0",
                borderwidth=1,
                font=dict(size=11, color="#172B4D"),
                yanchor="top",
                y=0.98,
                xanchor="left",
                x=0.02,
            ),
            showlegend=True,
        )
        st.plotly_chart(fig_map, use_container_width=True)

    with col_table:
        section_header("📋", "Locality Spatial Telemetry", "Interactive locality inspection and export")
        
        # Locality Inspector Selector
        loc_list = sorted(filtered_loc["locality"].tolist())
        selected_insp = st.selectbox("Inspect Locality Details:", options=loc_list, key="map_insp_loc") if loc_list else None
        
        if selected_insp:
            insp_data = filtered_loc[filtered_loc["locality"] == selected_insp].iloc[0]
            cat_label, cat_col = aqi_category_color(insp_data["aqi"])
            st.markdown(f"""
            <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-left:4px solid {cat_col}; border-radius:10px; padding:0.85rem 1.1rem; margin-bottom:0.8rem;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <div style="font-size:0.95rem; font-weight:800; color:#0F172A;">{insp_data['locality']}</div>
                        <div style="font-size:0.75rem; color:#64748B;">📍 {insp_data['lat']:.4f}°N, {insp_data['lon']:.4f}°E · Tier: {insp_data['density']}</div>
                    </div>
                    <div style="text-align:right;">
                        <span style="font-size:1.35rem; font-weight:800; color:{cat_col}; font-variant-numeric:tabular-nums;">{insp_data['aqi']:.1f}</span>
                        <div style="font-size:0.68rem; font-weight:700; color:#64748B;">{cat_label}</div>
                    </div>
                </div>
                <div style="margin-top:0.6rem; padding-top:0.5rem; border-top:1px solid #F1F5F9; font-size:0.76rem; color:#334155; display:flex; justify-content:space-between;">
                    <span>Station Density: <strong>{insp_data['station_density']:.2f} st/km²</strong></span>
                    <span>Confidence: <strong>{insp_data['data_conf']}</strong></span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        display_tbl = filtered_loc[["locality", "aqi", "density", "station_density", "data_conf"]].copy()
        display_tbl["aqi"] = display_tbl["aqi"].round(1)
        display_tbl["station_density"] = display_tbl["station_density"].round(2)
        display_tbl = display_tbl.rename(columns={
            "locality": "Locality",
            "aqi": "Mean AQI",
            "density": "Tier",
            "station_density": "St/km²",
            "data_conf": "Confidence"
        }).sort_values("Mean AQI", ascending=False)

        st.dataframe(display_tbl, use_container_width=True, height=270, hide_index=True)

        # CSV Download Button
        csv_data = display_tbl.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export Spatial Telemetry (CSV)",
            data=csv_data,
            file_name="locality_spatial_telemetry_lpu.csv",
            mime="text/csv",
            use_container_width=True,
            key="dl_spatial_csv"
        )
