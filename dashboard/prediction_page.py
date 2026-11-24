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
    {"name": "Connaught Central Core", "lat": 28.6315, "lon": 77.2167, "density": "High", "density_val": 5.4},
    {"name": "Okhla Industrial Phase-III", "lat": 28.5355, "lon": 77.2728, "density": "High", "density_val": 4.8},
    {"name": "Cyber City Tech Corridor", "lat": 28.4950, "lon": 77.0895, "density": "High", "density_val": 4.1},
    {"name": "Diplomatic Chanakya Enclave", "lat": 28.5983, "lon": 77.1925, "density": "High", "density_val": 5.8},
    {"name": "North Campus University Belt", "lat": 28.6900, "lon": 77.2100, "density": "Medium", "density_val": 2.6},
    {"name": "East Mayur Mixed Ward", "lat": 28.6080, "lon": 77.2980, "density": "Medium", "density_val": 2.2},
    {"name": "South Saket Metro Suburb", "lat": 28.5244, "lon": 77.2066, "density": "Medium", "density_val": 2.8},
    {"name": "West Janakpuri Residential Sector", "lat": 28.6219, "lon": 77.0878, "density": "Medium", "density_val": 1.8},
    {"name": "Narela Peri-Urban Edge", "lat": 28.8527, "lon": 77.0934, "density": "Low", "density_val": 0.7},
    {"name": "Yamuna Khadar Riverbed Hamlet", "lat": 28.6710, "lon": 77.2650, "density": "Low", "density_val": 0.4},
    {"name": "Bawana Rural-Industrial Border", "lat": 28.7980, "lon": 77.0320, "density": "Low", "density_val": 0.8},
    {"name": "Najafgarh Western Agricultural Fringe", "lat": 28.6120, "lon": 76.9850, "density": "Low", "density_val": 0.5},
]


def _get_locality_metadata():
    """
    Retrieves localities, coordinates, and monitoring density tiers dynamically
    from the processed or raw dataset, with fallback to default urban configuration.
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
                    lat=("latitude", "mean") if "latitude" in df.columns else (loc_col, lambda x: 28.63),
                    lon=("longitude", "mean") if "longitude" in df.columns else (loc_col, lambda x: 77.21),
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
    theme = st.session_state.get("theme", "Dark")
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
                color:{t['--accent-cyan']};font-weight:700;margin-bottom:0.4rem;">
                AI Prediction Engine · GBR Champion
            </div>
            <h1 style="margin:0;font-size:1.7rem !important;background:linear-gradient(135deg,
                {t['--text-primary']},{t['--accent-blue']});-webkit-background-clip:text;
                -webkit-text-fill-color:transparent;background-clip:text;">
                🔮 Prediction Studio
            </h1>
            <p style="margin:0.5rem 0 0;font-size:0.85rem;color:{t['--text-secondary']};">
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
        <div style="font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;
            font-weight:700;color:{t['--accent-blue']};margin-bottom:0.4rem;">
            Step 1 — Location & Monitoring Density
        </div>""", unsafe_allow_html=True)

        locality = st.selectbox("Select Locality", localities, key="pred_locality")
        density = density_map.get(locality, "Medium")
        lat, lon = coord_map.get(locality, (28.63, 77.21))
        density_val = float(density_val_map.get(locality, 3.0))

        density_colors = {"High": "#10b981", "Medium": "#f59e0b", "Low": "#ef4444"}
        st.markdown(f"""
        <div style="display:flex;gap:10px;align-items:center;margin-bottom:1rem;flex-wrap:wrap;">
            <span style="font-size:0.78rem;color:{t['--text-muted']};">
                📍 {lat:.4f}°N, {lon:.4f}°E
            </span>
            <span class="metric-pill" style="background:{density_colors.get(density, '#f59e0b')}22;
                color:{density_colors.get(density, '#f59e0b')};border:1px solid {density_colors.get(density, '#f59e0b')}44;">
                {density} Density ({density_val:.1f} stations/km²)
            </span>
        </div>""", unsafe_allow_html=True)

        # ── STEP 2: Weather ──────────────────────────────────────────
        st.markdown(f"""
        <div style="font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;
            font-weight:700;color:{t['--accent-blue']};margin-bottom:0.4rem;margin-top:0.8rem;">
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
        <div style="background:{t['--bg-elevated']};border:1px solid {t['--border']};
            border-radius:12px;padding:0.8rem 1rem;margin:0.5rem 0;
            display:flex;gap:1.5rem;flex-wrap:wrap;">
            <div>
                <div style="font-size:0.65rem;text-transform:uppercase;letter-spacing:0.08em;
                    color:{t['--text-muted']};">Ventilation Index</div>
                <div style="font-size:1.1rem;font-weight:800;color:{t['--accent-cyan']};">
                    {vent_idx:.2f}
                </div>
            </div>
            <div>
                <div style="font-size:0.65rem;text-transform:uppercase;letter-spacing:0.08em;
                    color:{t['--text-muted']};">Stagnation Index</div>
                <div style="font-size:1.1rem;font-weight:800;color:{t['--accent-purple']};">
                    {stagnation:.1f}
                </div>
            </div>
            <div>
                <div style="font-size:0.65rem;text-transform:uppercase;letter-spacing:0.08em;
                    color:{t['--text-muted']};">Rain Scavenging</div>
                <div style="font-size:1.1rem;font-weight:800;color:{t['--accent-green']};">
                    {scavenging:.2f}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── STEP 3: Pollutants ───────────────────────────────────────
        st.markdown(f"""
        <div style="font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;
            font-weight:700;color:{t['--accent-blue']};margin-bottom:0.4rem;margin-top:0.8rem;">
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
        predict_btn = st.button("🚀 Generate AQI Prediction", use_container_width=True, key="pred_btn")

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

        # ── AQI Gauges ────────────────────────────────────────────────
        section_header("🎯", "Predicted AQI & Data Confidence", "Real-time GBR model estimation with calibrated certainty")

        g1, g2 = st.columns(2)
        with g1:
            st.plotly_chart(
                gauge_chart(aqi_pred, "AQI Estimate", 0, 500, theme),
                use_container_width=True,
            )
        with g2:
            st.plotly_chart(
                gauge_chart(conf_score, "Data Confidence Score", 0, 100, theme, thresholds=[
                    (0,  40,  "#ef4444"),
                    (40, 65,  "#f59e0b"),
                    (65, 80,  "#f97316"),
                    (80, 100, "#10b981"),
                ]),
                use_container_width=True,
            )

        # ── AQI badge + Health Advisory ──────────────────────────────
        st.markdown(f"""
        <div style="background:{col_hex}18;border:1px solid {col_hex}44;
            border-left:5px solid {col_hex};border-radius:12px;
            padding:1rem 1.2rem;margin-bottom:0.8rem;">
            <div style="display:flex;align-items:center;gap:10px;margin-bottom:0.5rem;flex-wrap:wrap;">
                <span style="font-size:1.5rem;">{icon}</span>
                <span style="font-size:1.1rem;font-weight:800;color:{col_hex};">{cat}</span>
                <span style="font-size:1.6rem;font-weight:900;color:{t['--text-primary']};margin-left:auto;">
                    AQI {aqi_pred:.1f}
                </span>
            </div>
            <p style="margin:0;font-size:0.82rem;color:{t['--text-secondary']};">{advice_text}</p>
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
                            <span class="metric-pill pill-blue">{feat_imp}</span>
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
