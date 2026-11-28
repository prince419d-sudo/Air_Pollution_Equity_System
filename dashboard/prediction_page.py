"""
prediction_page.py — Premium Prediction Studio
Weather-Aware Air-Pollution Exposure Equity Analysis System
SIH 2026 | Problem ID: SIH26082
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import sys

# Ensure project root is in Python path for src imports
BASE = Path(__file__).parent.parent
if str(BASE) not in sys.path:
    sys.path.append(str(BASE))

from dashboard.theme_manager import (
    get_tokens, section_header, gauge_chart, radar_chart,
    aqi_category_color, aqi_badge_html, apply_plotly_theme, hex_to_rgba,
)
from src.prediction import AQIPredictionService

DEFAULT_LOCALITIES = [
    {"name": "LPU Campus (Chaheru, Phagwara)", "lat": 31.2549, "lon": 75.7046, "density": "Medium", "density_val": 2.8},
    {"name": "Chaheru & Law Gate Residential Belt", "lat": 31.2485, "lon": 75.6980, "density": "Low", "density_val": 0.8},
    {"name": "Phagwara Town & Industrial Area", "lat": 31.2240, "lon": 75.7708, "density": "Medium", "density_val": 2.2},
    {"name": "Jalandhar Civil Lines (CPCB/PPCB Station)", "lat": 31.3260, "lon": 75.5762, "density": "High", "density_val": 5.4},
    {"name": "Jalandhar Focal Point Industrial Hub", "lat": 31.3680, "lon": 75.5950, "density": "High", "density_val": 4.8},
    {"name": "Jalandhar Cantt & Rama Mandi", "lat": 31.2950, "lon": 75.6250, "density": "High", "density_val": 4.1},
    {"name": "Goraya Industrial & NH-44 Corridor", "lat": 31.1260, "lon": 75.7710, "density": "Low", "density_val": 0.7},
    {"name": "Phillaur & Sutlej River Belt", "lat": 31.0180, "lon": 75.7880, "density": "Low", "density_val": 0.4},
    {"name": "Kapurthala Town", "lat": 31.3723, "lon": 75.3821, "density": "High", "density_val": 3.8},
    {"name": "Nakodar Agricultural Belt", "lat": 31.1255, "lon": 75.4750, "density": "Low", "density_val": 0.5},
    {"name": "Kartarpur Highway & Timber Cluster", "lat": 31.4410, "lon": 75.4980, "density": "Medium", "density_val": 1.9},
    {"name": "Adampur Rural & Airfield Surroundings", "lat": 31.4330, "lon": 75.7200, "density": "Medium", "density_val": 1.7},
]


def _get_locality_metadata():
    """
    Retrieves localities, coordinates, and monitoring density tiers dynamically
    from the processed or raw dataset, with fallback to default LPU/Punjab urban configuration.
    """
    csv_path = BASE / "data/processed/cleaned_data.csv"
    if not csv_path.exists():
        csv_path = BASE / "data/raw/environmental_data.csv"

    if csv_path.exists():
        try:
            df = pd.read_csv(csv_path)
            loc_col = next((c for c in ["locality_name", "locality", "location", "area"] if c in df.columns), None)
            tier_col = next((c for c in ["monitoring_density_category", "density_category", "tier"] if c in df.columns), None)

            if loc_col and tier_col:
                loc_agg = df.groupby(loc_col).agg(
                    lat=("latitude", "mean") if "latitude" in df.columns else (loc_col, lambda x: 31.2549),
                    lon=("longitude", "mean") if "longitude" in df.columns else (loc_col, lambda x: 75.7046),
                    density=(tier_col, lambda x: x.mode()[0]),
                    density_val=("station_density_per_sqkm", "mean") if "station_density_per_sqkm" in df.columns else (tier_col, lambda x: 3.0),
                ).reset_index()

                localities = list(loc_agg[loc_col])
                density_map = dict(zip(loc_agg[loc_col], loc_agg["density"]))
                coord_map = {row[loc_col]: (float(row["lat"]), float(row["lon"])) for _, row in loc_agg.iterrows()}
                density_val_map = dict(zip(loc_agg[loc_col], loc_agg["density_val"]))
                return localities, density_map, coord_map, density_val_map
        except Exception:
            pass

    # Fallback to default
    localities = [item["name"] for item in DEFAULT_LOCALITIES]
    density_map = {item["name"]: item["tier"] if "tier" in item else item["density"] for item in DEFAULT_LOCALITIES}
    coord_map = {item["name"]: (item["lat"], item["lon"]) for item in DEFAULT_LOCALITIES}
    density_val_map = {item["name"]: item["density_val"] for item in DEFAULT_LOCALITIES}
    return localities, density_map, coord_map, density_val_map


def render_prediction():
    theme = st.session_state.get("theme", "Light")
    t = get_tokens(theme)

    # Initialize Prediction Service
    try:
        service = AQIPredictionService()
    except Exception as e:
        st.error(f"Prediction engine initialization error: {e}")
        st.info("Please verify that models/best_model.pkl and models/preprocessor.pkl exist.")
        return

    localities, density_map, coord_map, density_val_map = _get_locality_metadata()

    # ── Header ────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="hero-banner" style="padding:1.8rem 2rem; margin-bottom:1rem;">
        <div style="position:relative;z-index:1;">
            <div style="font-size:0.7rem;text-transform:uppercase;letter-spacing:0.12em;
                color:#059669;font-weight:700;margin-bottom:0.4rem;">
                AI Prediction Engine · GBR Champion
            </div>
            <h1 style="margin:0;font-size:1.75rem !important;color:#172B4D;">
                🔮 Prediction Studio
            </h1>
            <p style="margin:0.5rem 0 0;font-size:0.88rem;color:#64748B;">
                Enter environmental & meteorological telemetry to generate localized AQI predictions
                with calibrated prediction intervals, multi-factor data confidence, and health advisories.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Two-panel layout ──────────────────────────────────────────────
    left_col, right_col = st.columns([0.95, 1.05], gap="large")

    with left_col:
        # ── STEP 1: Location ─────────────────────────────────────────
        st.markdown(f"""
        <div style="font-size:0.7rem;text-transform:uppercase;letter-spacing:0.1em;
            font-weight:700;color:#059669;margin-bottom:0.4rem;">
            Step 1 — Location & Monitoring Density
        </div>""", unsafe_allow_html=True)

        default_loc = "LPU Campus (Chaheru, Phagwara)"
        default_idx = localities.index(default_loc) if default_loc in localities else 0
        locality = st.selectbox("Select Locality", localities, index=default_idx, key="pred_locality")
        density = density_map.get(locality, "Medium")
        lat, lon = coord_map.get(locality, (31.2549, 75.7046))
        density_val = float(density_val_map.get(locality, 3.0))

        density_colors = {"High": "#16A34A", "Medium": "#F59E0B", "Low": "#EF4444"}
        st.markdown(f"""
        <div style="display:flex;gap:10px;align-items:center;margin-bottom:1rem;flex-wrap:wrap;">
            <span style="font-size:0.78rem;color:{t['--text-muted']};">
                📍 {lat:.4f}°N, {lon:.4f}°E
            </span>
            <span class="metric-pill" style="background:{density_colors.get(density, '#F59E0B')}15;
                color:{density_colors.get(density, '#F59E0B')};border:1px solid {density_colors.get(density, '#F59E0B')}44;font-weight:700;border-radius:999px;padding:3px 10px;font-size:0.72rem;">
                {density} Density ({density_val:.1f} stations/km²)
            </span>
        </div>""", unsafe_allow_html=True)

        # ── STEP 2: Weather ──────────────────────────────────────────
        st.markdown(f"""
        <div style="font-size:0.7rem;text-transform:uppercase;letter-spacing:0.1em;
            font-weight:700;color:#059669;margin-bottom:0.4rem;margin-top:0.8rem;">
            Step 2 — Meteorological Parameters
        </div>""", unsafe_allow_html=True)

        wc1, wc2 = st.columns(2)
        with wc1:
            temp     = st.slider("Temperature (°C)",  -5.0, 50.0, 26.0, 0.5, key="pred_temp")
            wind_spd = st.slider("Wind Speed (m/s)",   0.0, 25.0,  3.2, 0.2, key="pred_wsp")
            rainfall = st.slider("Rainfall (mm)",       0.0, 50.0,  0.0, 0.5, key="pred_rain")
        with wc2:
            humidity = st.slider("Relative Humidity (%)", 10.0, 100.0, 55.0, 1.0, key="pred_hum")
            wind_dir = st.slider("Wind Direction (°)",     0.0, 360.0, 310.0, 5.0, key="pred_wdir")

        # Atmospheric indicators live preview
        vent_idx = wind_spd * (1.0 + temp / 50.0)
        stagnation = (humidity / 100.0) * max(0.0, 35.0 - wind_spd)
        scavenging = np.exp(-rainfall / 8.0)

        st.markdown(f"""
        <div style="background:#FFFFFF;border:1px solid #E2E8F0;
            border-radius:12px;padding:0.85rem 1rem;margin:0.6rem 0;
            display:flex;gap:1.5rem;flex-wrap:wrap;box-shadow:0 1px 3px rgba(23,43,77,0.04);">
            <div>
                <div style="font-size:0.65rem;text-transform:uppercase;letter-spacing:0.08em;
                    color:{t['--text-muted']};font-weight:600;">Ventilation Index</div>
                <div style="font-size:1.15rem;font-weight:800;color:#0F766E;">
                    {vent_idx:.2f}
                </div>
            </div>
            <div>
                <div style="font-size:0.65rem;text-transform:uppercase;letter-spacing:0.08em;
                    color:{t['--text-muted']};font-weight:600;">Stagnation Index</div>
                <div style="font-size:1.15rem;font-weight:800;color:#7C3AED;">
                    {stagnation:.1f}
                </div>
            </div>
            <div>
                <div style="font-size:0.65rem;text-transform:uppercase;letter-spacing:0.08em;
                    color:{t['--text-muted']};font-weight:600;">Rain Scavenging</div>
                <div style="font-size:1.15rem;font-weight:800;color:#16A34A;">
                    {scavenging:.2f}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── STEP 3: Pollutants ───────────────────────────────────────
        st.markdown(f"""
        <div style="font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;
            font-weight:700;color:{t.get('--accent-emerald', '#059669')};margin-bottom:0.4rem;margin-top:0.8rem;">
            Step 3 — Pollutant Telemetry
        </div>""", unsafe_allow_html=True)

        pc1, pc2, pc3 = st.columns(3)
        with pc1:
            pm25 = st.number_input("PM2.5 (μg/m³)", 0.0, 600.0, 78.0, 1.0, key="pred_pm25")
            no2  = st.number_input("NO₂ (μg/m³)",    0.0, 300.0, 42.0, 1.0, key="pred_no2")
        with pc2:
            pm10 = st.number_input("PM10 (μg/m³)",   0.0, 800.0, 150.0, 2.0, key="pred_pm10")
            so2  = st.number_input("SO₂ (μg/m³)",    0.0, 250.0, 18.0, 1.0, key="pred_so2")
        with pc3:
            co   = st.number_input("CO (mg/m³)",     0.0,  50.0,  1.4, 0.1, key="pred_co")
            o3   = st.number_input("O₃ (μg/m³)",     0.0, 300.0, 48.0, 1.0, key="pred_o3")

        st.markdown("<br>", unsafe_allow_html=True)
        # Interactive live recalculation happens on every input change; button adds explicitly to history log
        predict_btn = st.button("📌 Log Scenario to Session History", use_container_width=True, key="pred_btn")

    with right_col:
        # Build payload matching the actual trained ML model schema
        input_payload = {
            "locality_name": locality,
            "monitoring_density_category": density,
            "station_density_per_sqkm": density_val,
            "temperature_c": float(temp),
            "relative_humidity_pct": float(humidity),
            "wind_speed_mps": float(wind_spd),
            "wind_direction_deg": float(wind_dir),
            "rainfall_mm": float(rainfall),
            "pm2_5_ugm3": float(pm25),
            "pm10_ugm3": float(pm10),
            "no2_ugm3": float(no2),
            "so2_ugm3": float(so2),
            "co_mgm3": float(co),
            "o3_ugm3": float(o3),
        }

        # Run full production inference pipeline
        try:
            pred_result = service.predict_aqi(input_payload, confidence_level=0.95)
            aqi_pred     = pred_result["predicted_aqi"]
            cat          = pred_result["category"]
            col_hex      = pred_result["category_color"]
            advice_text  = pred_result["health_advisory"]
            p_int        = pred_result["prediction_interval"]
            lo_int       = p_int["lower_bound"]
            hi_int       = p_int["upper_bound"]
            half_width   = p_int["interval_half_width"]
            data_conf    = pred_result["data_confidence"]
            conf_score   = data_conf["score"]
            conf_rating  = data_conf["rating"]
            key_factors  = pred_result.get("key_factors", [])
            guidance     = pred_result.get("actionable_guidance", [])
        except Exception as e:
            st.error(f"Inference execution error: {e}")
            return

        cat_badge_map = {
            "Good": "🟢", "Satisfactory": "🟢", "Moderate": "🟡",
            "Poor": "🟠", "Very Poor": "🟣", "Severe": "🔴"
        }
        icon = cat_badge_map.get(cat, "⚪")

        # ── Sleek KPI Cards (Replaced bulky radial gauges) ─────────────
        section_header("", "Forecast Result & Data Confidence", "Empirical GBR model estimation with calibrated certainty")

        st.markdown(f"""
        <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap:12px; margin-bottom:1rem;">
            <div class="stat-card" style="text-align:left; padding:1.1rem 1.25rem;">
                <div class="sc-label" style="display:flex; justify-content:space-between; align-items:center;">
                    <span>Predicted AQI</span>
                    <span class="metric-pill" style="background:{col_hex}14; color:{col_hex}; border:1px solid {col_hex}33;">{cat}</span>
                </div>
                <div class="sc-val" style="color:#0F172A; font-size:2rem; margin:0.35rem 0;">{aqi_pred:.1f}</div>
                <div class="sc-delta" style="color:{col_hex}; font-weight:600;">{cat} Standard Tier</div>
            </div>
            <div class="stat-card" style="text-align:left; padding:1.1rem 1.25rem;">
                <div class="sc-label" style="display:flex; justify-content:space-between; align-items:center;">
                    <span>Data Confidence</span>
                    <span class="metric-pill pill-green">{conf_rating}</span>
                </div>
                <div class="sc-val" style="color:#059669; font-size:2rem; margin:0.35rem 0;">{conf_score:.1f}%</div>
                <div class="sc-delta">Ground-truth sensor coverage score</div>
            </div>
            <div class="stat-card" style="text-align:left; padding:1.1rem 1.25rem;">
                <div class="sc-label" style="display:flex; justify-content:space-between; align-items:center;">
                    <span>95% Uncertainty Bound</span>
                    <span class="metric-pill" style="background:#F1F5F9; color:#475569; border:1px solid #E2E8F0;">GBR Residuals</span>
                </div>
                <div class="sc-val" style="color:#0F766E; font-size:2rem; margin:0.35rem 0;">±{half_width:.1f}</div>
                <div class="sc-delta">Interval: [{lo_int:.1f} – {hi_int:.1f}] AQI</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Sleek Continuous AQI Spectrum Meter ──────────────────────
        pct_pos = min(100.0, max(0.0, (aqi_pred / 500.0) * 100.0))
        st.markdown(f"""
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px; padding:0.95rem 1.2rem; margin-bottom:1rem;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                <span style="font-size:0.72rem; font-weight:700; text-transform:uppercase; letter-spacing:0.06em; color:#475569;">
                    Continuous AQI Spectrum (0 – 500)
                </span>
                <span style="font-size:0.78rem; font-weight:700; color:{col_hex};">
                    Current: {aqi_pred:.1f} ({cat})
                </span>
            </div>
            <div style="position:relative; height:10px; border-radius:999px; background:linear-gradient(to right, #15803D 0%, #84CC16 20%, #F59E0B 40%, #EA580C 60%, #DC2626 80%, #7F1D1D 100%); margin:0.9rem 0 0.5rem 0;">
                <div style="position:absolute; left:calc({pct_pos:.1f}% - 6px); top:-5px; width:12px; height:20px; background:#0F172A; border:2px solid #FFFFFF; border-radius:4px; box-shadow:0 1px 3px rgba(0,0,0,0.35);"></div>
            </div>
            <div style="display:flex; justify-content:space-between; font-size:0.65rem; color:#64748B; font-weight:600;">
                <span>0 Good</span>
                <span>100 Satisfactory</span>
                <span>200 Moderate</span>
                <span>300 Poor</span>
                <span>400 Very Poor</span>
                <span>500 Severe</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Health Advisory ──────────────────────────────────────────
        st.markdown(f"""
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px;
            padding:0.95rem 1.2rem; margin-bottom:1rem; box-shadow:0 1px 2px rgba(15,23,42,0.02);">
            <div style="display:flex; align-items:center; gap:8px; margin-bottom:0.35rem;">
                <span style="font-size:0.8rem; font-weight:800; text-transform:uppercase; letter-spacing:0.06em; color:{col_hex};">
                    Health Advisory & Guidance
                </span>
            </div>
            <p style="margin:0; font-size:0.84rem; color:#475569; line-height:1.55;">{advice_text}</p>
        </div>
        """, unsafe_allow_html=True)

        # ── Prediction Interval Bar ──────────────────────────────────
        section_header("📐", "95% Calibrated Prediction Interval", f"[{lo_int:.1f} – {hi_int:.1f}] AQI (±{half_width:.1f})")

        fig_int = go.Figure()
        fig_int.add_trace(go.Bar(
            x=[lo_int], y=["Interval"], orientation="h",
            marker_color="rgba(0,0,0,0)", showlegend=False, hoverinfo="skip",
        ))
        fig_int.add_trace(go.Bar(
            x=[max(0.1, hi_int - lo_int)], y=["Interval"], orientation="h",
            base=lo_int,
            marker_color=hex_to_rgba(col_hex, 0.35),
            name=f"[{lo_int:.1f} – {hi_int:.1f}]",
            hovertemplate=f"Lower: {lo_int:.1f}<br>Estimate: {aqi_pred:.1f}<br>Upper: {hi_int:.1f}<extra></extra>",
        ))
        fig_int.add_vline(x=aqi_pred, line_color=col_hex, line_width=3,
                          annotation_text=f"AQI {aqi_pred:.1f}", annotation_position="top")

        apply_plotly_theme(fig_int, theme)
        fig_int.update_layout(
            barmode="stack",
            height=125,
            margin=dict(l=10, r=20, t=25, b=20),
            showlegend=False,
            yaxis_visible=False,
            xaxis=dict(range=[0, 500], title="AQI Scale"),
        )
        st.plotly_chart(fig_int, use_container_width=True)

        # ── Radar Chart ──────────────────────────────────────────────
        section_header("🕸️", "Multi-Pollutant Balance", "Normalized pollutant exposure profile")

        radar_vals = [
            min(1.0, pm25 / 250.0),
            min(1.0, pm10 / 400.0),
            min(1.0, no2  / 150.0),
            min(1.0, so2  / 100.0),
            min(1.0, co   / 10.0),
            min(1.0, o3   / 180.0),
        ]
        st.plotly_chart(
            radar_chart(["PM2.5", "PM10", "NO₂", "SO₂", "CO", "O₃"],
                        radar_vals, "Pollutant Exposure Levels", theme),
            use_container_width=True,
        )

        # ── Factor Attribution Cards ─────────────────────────────────
        if key_factors:
            section_header("🧩", "Local Explanations", "Top features influencing this prediction")
            for factor in key_factors[:3]:
                feat_name = factor.get("feature", "Factor")
                feat_val  = factor.get("value", "")
                feat_imp  = factor.get("impact", "")
                feat_exp  = factor.get("explanation", "")
                st.markdown(f"""
                <div class="feature-card" style="padding:0.75rem 1rem;margin-bottom:6px;">
                    <div style="flex:1;">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                            <span style="font-weight:700;font-size:0.83rem;color:{t['--text-primary']};">{feat_name}</span>
                            <span class="metric-pill pill-green">{feat_imp}</span>
                        </div>
                        <div style="font-size:0.76rem;color:{t['--text-muted']};margin-top:2px;">{feat_exp}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        # ── Save prediction to session state ─────────────────────────
        if predict_btn:
            record = dict(
                Timestamp=datetime.now().strftime("%H:%M:%S"),
                Locality=locality,
                AQI=round(aqi_pred, 1),
                Category=cat,
                Confidence=f"{conf_score:.1f}% ({conf_rating})",
                Density=density,
            )
            st.session_state["prediction_history"].append(record)
            st.success(f"✅ Prediction saved — AQI {aqi_pred:.1f} ({cat}) for {locality}")

        # ── Export report button ──────────────────────────────────────
        report_txt = (
            f"AirEquity AI — Localized Prediction Report\n"
            f"{'='*50}\n"
            f"Locality:              {locality}\n"
            f"Coordinates:           {lat:.4f}°N, {lon:.4f}°E\n"
            f"Monitoring Density:    {density} ({density_val:.1f} stations/sqkm)\n"
            f"Timestamp:             {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"Model Used:            Gradient Boosting Regressor (Champion)\n"
            f"{'-'*50}\n"
            f"Predicted AQI:         {aqi_pred:.1f}\n"
            f"Category:              {cat}\n"
            f"95% Prediction Interval: [{lo_int:.1f}, {hi_int:.1f}] AQI\n"
            f"Data Confidence:       {conf_score:.1f}% ({conf_rating})\n"
            f"Health Advisory:       {advice_text}\n"
            f"{'-'*50}\n"
            f"Input Parameters:\n"
            f"  Temperature:         {temp:.1f} °C\n"
            f"  Relative Humidity:   {humidity:.0f} %\n"
            f"  Wind Speed:          {wind_spd:.1f} m/s\n"
            f"  Wind Direction:      {wind_dir:.0f} °\n"
            f"  Rainfall:            {rainfall:.1f} mm\n"
            f"  PM2.5:               {pm25:.1f} ug/m3\n"
            f"  PM10:                {pm10:.1f} ug/m3\n"
            f"  NO2:                 {no2:.1f} ug/m3\n"
            f"  SO2:                 {so2:.1f} ug/m3\n"
            f"  CO:                  {co:.2f} mg/m3\n"
            f"  O3:                  {o3:.1f} ug/m3\n"
        )
        st.download_button(
            "📄 Download Prediction Report",
            data=report_txt,
            file_name=f"prediction_{locality.replace(' ','_')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
