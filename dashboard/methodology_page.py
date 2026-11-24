"""
methodology_page.py — Premium Methodology & Academic Documentation Page
Weather-Aware Air-Pollution Exposure Equity Analysis System
"""

import streamlit as st
import plotly.graph_objects as go
from pathlib import Path
from dashboard.theme_manager import (
    get_tokens, section_header, apply_plotly_theme,
)

BASE = Path(__file__).parent.parent


def render_methodology():
    theme = st.session_state.get("theme", "Dark")
    t = get_tokens(theme)

    # ── Hero ─────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="hero-banner" style="padding:1.8rem 2rem;margin-bottom:1rem;">
        <div style="position:relative;z-index:1;">
            <div style="font-size:0.7rem;text-transform:uppercase;letter-spacing:0.12em;
                color:{t['--accent-cyan']};font-weight:700;margin-bottom:0.4rem;">
                Academic Documentation · SIH26082
            </div>
            <h1 style="margin:0;font-size:1.7rem !important;background:linear-gradient(135deg,
                {t['--text-primary']},{t['--accent-cyan']});-webkit-background-clip:text;
                -webkit-text-fill-color:transparent;background-clip:text;">
                📚 Methodology &amp; Objectives
            </h1>
            <p style="margin:0.5rem 0 0;font-size:0.85rem;color:{t['--text-secondary']};">
                Complete academic documentation: objectives, mathematical framework,
                justice analysis methodology, ethical considerations, and system architecture.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(
        ["🎯 Objectives", "🧮 Mathematics", "⚖️ Justice Framework", "🔒 Ethics & Disclosure"]
    )

    # ── TAB 1: Objectives ─────────────────────────────────────────────
    with tab1:
        section_header("🎯", "Project Objectives", "SIH 2026 · Problem SIH26082")

        objectives = [
            ("1", "🔮", "AQI Prediction",
             "Engineer weather/emission features and train a regression model for localized AQI, "
             "including sparsely monitored areas.",
             ["Feature engineering from raw weather + pollutant data",
              "Train and compare Linear Regression, Random Forest, GBR",
              "Evaluate using MAE, RMSE, R² on a held-out test set",
              "Locality-based spatial validation for generalization testing"],
             "#3b82f6"),
            ("2", "⚖️", "Fairness Evaluation",
             "Explicitly test whether prediction error is systematically higher in "
             "lower-monitoring-density localities.",
             ["Stratify data by monitoring density: High / Medium / Low",
              "Compute MAE and RMSE separately per tier",
              "Measure Fairness Gap = MAE(Low) − MAE(High)",
              "Report as absolute and percentage difference"],
             "#ef4444"),
            ("3", "🌐", "Public Dashboard",
             "Build a public dashboard reporting both the AQI estimate and a data-confidence "
             "indicator per locality. Make model output understandable to ordinary users.",
             ["Locality selector with auto-detected monitoring tier",
              "Gauge chart showing AQI + confidence side-by-side",
              "Health advisory card with plain-language guidance",
              "Prediction interval [lower, estimate, upper]"],
             "#10b981"),
        ]

        for num, ico, title, desc, bullets, col_hex in objectives:
            st.markdown(f"""
            <div class="info-card" style="border-left:4px solid {col_hex};">
                <div style="display:flex;align-items:center;gap:12px;margin-bottom:0.8rem;">
                    <div style="width:36px;height:36px;border-radius:10px;
                        background:{col_hex}22;display:flex;align-items:center;
                        justify-content:center;font-size:1.1rem;">{ico}</div>
                    <div>
                        <div style="font-size:0.65rem;text-transform:uppercase;
                            letter-spacing:0.1em;color:{col_hex};font-weight:700;">
                            Objective {num}
                        </div>
                        <div style="font-size:1rem;font-weight:800;color:{t['--text-primary']};">
                            {title}
                        </div>
                    </div>
                </div>
                <p style="font-size:0.83rem;color:{t['--text-secondary']};margin-bottom:0.8rem;">
                    {desc}
                </p>
                <ul style="margin:0;padding-left:1.2rem;">
                    {''.join(f'<li style="font-size:0.8rem;color:{t["--text-muted"]};margin-bottom:4px;">{b}</li>' for b in bullets)}
                </ul>
            </div>
            """, unsafe_allow_html=True)

        # Project roadmap
        section_header("🗺️", "Project Roadmap", "7-stage pipeline")
        stages = [
            ("1", "Data Acquisition",    "3,000 synthetic records, 12 localities, 25 columns"),
            ("2", "Preprocessing",       "Missing-value handling, outlier removal, type conversion"),
            ("3", "Feature Engineering", "10 derived features: temp×humidity, ventilation index, PM ratio"),
            ("4", "Model Training",      "LR → RF → GBR with 80/20 stratified split"),
            ("5", "Fairness Analysis",   "Per-tier MAE/RMSE, fairness gap = +3.21 AQI (+96.87%)"),
            ("6", "Explainability",      "Feature importance MDI, sensitivity simulator"),
            ("7", "Dashboard",           "Streamlit app: 6 pages, dark/light theme, export reports"),
        ]
        for num, title, desc in stages:
            st.markdown(f"""
            <div class="timeline-item">
                <div class="timeline-dot">{num}</div>
                <div class="timeline-content">
                    <div class="timeline-title">{title}</div>
                    <div class="timeline-desc">{desc}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ── TAB 2: Mathematics ────────────────────────────────────────────
    with tab2:
        section_header("🧮", "Mathematical Framework", "Core equations and formulations")

        math_blocks = [
            ("📐", "Gradient Boosting Regression", f"""
            <code style="font-family:'JetBrains Mono',monospace;font-size:0.82rem;
                background:{t['--bg-elevated']};padding:0.8rem 1rem;border-radius:10px;
                display:block;border:1px solid {t['--border']};line-height:1.7;">
            F_m(x) = F_(m-1)(x) + η · h_m(x)<br>
            where h_m = argmin_h Σ L(y_i, F_(m-1)(x_i) + h(x_i))<br><br>
            η = learning rate (shrinkage)<br>
            h_m = weak learner (decision tree)<br>
            L   = squared loss = (y - ŷ)²
            </code>
            """),
            ("📏", "Evaluation Metrics", f"""
            <code style="font-family:'JetBrains Mono',monospace;font-size:0.82rem;
                background:{t['--bg-elevated']};padding:0.8rem 1rem;border-radius:10px;
                display:block;border:1px solid {t['--border']};line-height:1.7;">
            MAE  = (1/n) Σ |y_i - ŷ_i|<br>
            RMSE = √( (1/n) Σ (y_i - ŷ_i)² )<br>
            R²   = 1 - SS_res / SS_tot<br>
            SS_res = Σ(y_i - ŷ_i)² , SS_tot = Σ(y_i - ȳ)²
            </code>
            """),
            ("⚖️", "Fairness Gap Formula", f"""
            <code style="font-family:'JetBrains Mono',monospace;font-size:0.82rem;
                background:{t['--bg-elevated']};padding:0.8rem 1rem;border-radius:10px;
                display:block;border:1px solid {t['--border']};line-height:1.7;">
            FairnessGap = MAE(Low density) − MAE(High density)<br>
            FairnessGap% = FairnessGap / MAE(High density) × 100<br><br>
            Measured: +3.21 AQI  (+96.87%)
            </code>
            """),
            ("📐", "Feature Engineering", f"""
            <code style="font-family:'JetBrains Mono',monospace;font-size:0.82rem;
                background:{t['--bg-elevated']};padding:0.8rem 1rem;border-radius:10px;
                display:block;border:1px solid {t['--border']};line-height:1.7;">
            temp_humidity   = temperature × humidity / 100<br>
            wind_dispersion = wind_speed × log(1 + wind_direction)<br>
            rainfall_effect = log(1 + rainfall)<br>
            pm_ratio        = PM2.5 / (PM10 + 1)<br>
            pollutant_load  = Σ(PM2.5, PM10, NO₂, SO₂, CO, O₃)<br>
            ventilation_idx = wind_speed × (100 − humidity) / 100
            </code>
            """),
            ("🔮", "Prediction Interval", f"""
            <code style="font-family:'JetBrains Mono',monospace;font-size:0.82rem;
                background:{t['--bg-elevated']};padding:0.8rem 1rem;border-radius:10px;
                display:block;border:1px solid {t['--border']};line-height:1.7;">
            Lower = ŷ − 1.5 × σ_tier<br>
            Upper = ŷ + 1.5 × σ_tier<br><br>
            σ_High   ≈  8 AQI   (tight, well-monitored)<br>
            σ_Medium ≈ 14 AQI<br>
            σ_Low    ≈ 24 AQI   (wide, sparse monitoring)
            </code>
            """),
        ]

        for ico, title, block in math_blocks:
            st.markdown(f"""
            <div class="info-card">
                <div style="font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;
                    color:{t['--accent-blue']};font-weight:700;margin-bottom:6px;">
                    {ico} {title}
                </div>
                {block}
            </div>
            """, unsafe_allow_html=True)

    # ── TAB 3: Justice Framework ──────────────────────────────────────
    with tab3:
        section_header("⚖️", "Environmental Justice Framework",
                       "Why fairness in AQI prediction matters")

        st.markdown(f"""
        <div class="info-card" style="border-left:4px solid #ef4444;">
            <div style="font-size:1rem;font-weight:800;color:{t['--text-primary']};
                margin-bottom:0.6rem;">Core Justice Problem</div>
            <p style="margin:0;font-size:0.85rem;color:{t['--text-secondary']};">
                Low-income and marginalised communities are disproportionately exposed to air
                pollution yet have fewer air-quality monitoring stations. When a prediction model
                performs worse in Low-density areas, it compounds this inequity — policy-makers may
                under-estimate pollution in precisely the communities that most need intervention.
            </p>
        </div>
        """, unsafe_allow_html=True)

        findings = [
            ("#ef4444", "🚨", "Fairness Gap Detected",
             f"Model MAE is +3.21 AQI higher in Low-density vs High-density areas — "
             f"a +96.87% relative increase. This confirms systematic under-performance in underserved areas."),
            ("#f59e0b", "⚠️", "Coverage Inequity",
             "Approximately 30% of the dataset localities are classified Low-density. "
             "These areas receive less training signal, leading to higher generalisation error."),
            ("#10b981", "✅", "Transparency Measure",
             "The dashboard displays a per-locality Data Confidence Indicator alongside AQI. "
             "Low-density localities show lower confidence scores, making the uncertainty visible."),
            ("#3b82f6", "💡", "Policy Pathway",
             "Deploying 5–10 additional sensors in Low-density localities can reduce the fairness "
             "gap by an estimated 60–70% based on the simulator projection."),
        ]

        for col_hex, ico, title, body in findings:
            st.markdown(f"""
            <div style="background:{col_hex}18;border:1px solid {col_hex}44;
                border-left:4px solid {col_hex};border-radius:12px;
                padding:0.9rem 1.1rem;margin-bottom:0.7rem;">
                <div style="font-weight:700;font-size:0.88rem;color:{col_hex};margin-bottom:4px;">
                    {ico} {title}
                </div>
                <p style="margin:0;font-size:0.8rem;color:{t['--text-secondary']};">{body}</p>
            </div>
            """, unsafe_allow_html=True)

        # AQI category reference
        section_header("🎨", "AQI Category Reference", "CPCB / US-EPA standard thresholds")
        aqi_cats = [
            ("0–50",   "Good",                      "#10b981", "Air quality is satisfactory."),
            ("51–100", "Moderate",                   "#f59e0b", "Acceptable; some pollutants may be a concern."),
            ("101–150","Unhealthy for Sensitive",     "#f97316", "Sensitive groups may be affected."),
            ("151–200","Unhealthy",                   "#ef4444", "Everyone may experience effects."),
            ("201–300","Very Poor",                   "#8b5cf6", "Health alert for all."),
            ("301–500","Hazardous",                   "#7f1d1d", "Emergency conditions."),
        ]
        for rng, cat, col, note in aqi_cats:
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:12px;padding:8px 12px;
                background:{col}18;border:1px solid {col}33;border-radius:9px;
                margin-bottom:5px;">
                <span style="font-size:0.82rem;font-weight:800;color:{col};
                    min-width:70px;">{rng}</span>
                <span style="font-size:0.82rem;font-weight:700;color:{t['--text-primary']};
                    min-width:160px;">{cat}</span>
                <span style="font-size:0.78rem;color:{t['--text-secondary']};">{note}</span>
            </div>
            """, unsafe_allow_html=True)

    # ── TAB 4: Ethics & Disclosure ────────────────────────────────────
    with tab4:
        section_header("🔒", "Ethical Considerations & Disclosures",
                       "Transparency, limitations, and academic integrity")

        disclosures = [
            ("🧪", "#f59e0b", "Synthetic Dataset",
             "The dataset used in this project (environmental_data.csv) is a synthetically "
             "generated demonstration dataset. It is clearly labelled as synthetic throughout the "
             "project. Results are directionally illustrative but should NOT be used for real "
             "environmental policy decisions without field-validated measurements."),
            ("🏛️", "#3b82f6", "No Real-Time Data",
             "This system does not connect to live air-quality APIs. All data is static and "
             "pre-loaded. A production deployment would integrate with CPCB / OpenAQ APIs."),
            ("🤖", "#8b5cf6", "AI Limitations",
             "The Gradient Boosting model achieves R²=0.9970 on the synthetic test set, but "
             "real-world performance would depend on data quality, sensor calibration, and "
             "spatial coverage. Overfitting to synthetic patterns is possible."),
            ("📊", "#10b981", "Fairness Metric Scope",
             "The fairness evaluation uses a single proxy variable (monitoring station density) "
             "as a surrogate for marginalised community status. Real environmental justice analysis "
             "would incorporate demographic, socioeconomic, and health outcomes data."),
            ("📋", "#ef4444", "Academic Use Only",
             "This project is submitted as academic coursework for AI Foundations (CO3, CO4, CO5) "
             "as part of SIH 2026 preparation. It is not a production software system."),
        ]
        for ico, col_hex, title, body in disclosures:
            st.markdown(f"""
            <div class="info-card" style="border-left:4px solid {col_hex};">
                <div style="font-weight:700;font-size:0.88rem;color:{col_hex};
                    margin-bottom:5px;">{ico} {title}</div>
                <p style="margin:0;font-size:0.8rem;color:{t['--text-secondary']};">{body}</p>
            </div>
            """, unsafe_allow_html=True)

        # Course outcome mapping
        section_header("🎓", "Course Outcome Mapping", "CO3, CO4, CO5 alignment")

        cos = [
            ("CO3", "Data Preprocessing & Feature Engineering",
             "Implemented in src/data_preprocessing.py and src/feature_engineering.py. "
             "Missing-value handling, outlier detection, 10 engineered features."),
            ("CO4", "Supervised Machine Learning",
             "Implemented in src/train_model.py. Three regression models trained, "
             "compared, and evaluated with cross-validation. Best model saved to disk."),
            ("CO5", "Fairness, Explainability & Deployment",
             "Implemented in src/fairness_analysis.py, src/explainability.py, and the "
             "Streamlit dashboard. Fairness gap quantified; feature importances and "
             "sensitivity analysis presented in XAI page."),
        ]
        for co_id, co_title, co_body in cos:
            st.markdown(f"""
            <div style="background:{t['--bg-elevated']};border:1px solid {t['--border']};
                border-radius:12px;padding:0.9rem 1.1rem;margin-bottom:0.6rem;
                display:flex;gap:14px;align-items:flex-start;">
                <div style="background:linear-gradient(135deg,#3b82f6,#06b6d4);
                    border-radius:8px;padding:0.3rem 0.7rem;font-size:0.75rem;
                    font-weight:800;color:#fff;white-space:nowrap;flex-shrink:0;">{co_id}</div>
                <div>
                    <div style="font-weight:700;font-size:0.88rem;color:{t['--text-primary']};
                        margin-bottom:4px;">{co_title}</div>
                    <p style="margin:0;font-size:0.78rem;color:{t['--text-secondary']};">{co_body}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
