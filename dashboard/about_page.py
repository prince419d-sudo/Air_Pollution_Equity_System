"""
about_page.py — System Architecture, Data & Methodological Documentation
"""

import streamlit as st
from dashboard.theme_manager import get_tokens, section_header

def render_about():
    theme = st.session_state.get("theme", "Light")
    t = get_tokens(theme)

    # ── Header Banner ────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="hero-banner">
        <div style="position:relative; z-index:1;">
            <div style="font-size:0.7rem; font-weight:700; text-transform:uppercase; letter-spacing:0.12em; color:#059669; margin-bottom:0.35rem;">
                Platform Architecture &amp; Specifications · Section 11
            </div>
            <h1 style="margin:0; font-size:1.75rem !important; color:#172B4D;">
                ℹ️ About Platform &amp; System Architecture
            </h1>
            <p style="margin:0.5rem 0 0; font-size:0.88rem; color:#64748B;">
                Comprehensive specification of system architecture, dataset origins, preprocessing methodologies, and formal evaluation frameworks.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Multi-Tab Technical Breakdown ────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Dataset & Preprocessing",
        "⚙️ Feature Engineering",
        "🛡️ Limitations & Assumptions",
        "🎯 Methodological Framework"
    ])

    with tab1:
        st.markdown("""
        ### 1. Data Provenance & Cleaning Pipeline
        The system processes continuous environmental telemetry spanning 3,000 hourly observations across 12 monitoring zones centered on Lovely Professional University (LPU), Phagwara, Jalandhar, and surrounding Doaba districts of Punjab.
        
        #### Preprocessing Pipeline Steps:
        1. **Deduplication & Record Integrity:** Unique record IDs verified; timestamp continuity validated.
        2. **Missing Value Imputation:** Missing numerical coordinates and readings handled via stratified median imputation based on monitoring tier and temporal locality.
        3. **Outlier Filtering:** Physics-based boundary clamping (e.g., relative humidity bounded between 0–100%, negative pollutant concentrations zeroed, wind speed clamped to valid aerodynamic bounds).
        4. **Categorical Normalization:** One-hot encoding of `monitoring_density_category` with explicit reference levels (`High`, `Medium`, `Low`).
        5. **Scalable Feature Transformations:** Quantile-preserving standard scaling applied within the `scikit-learn` pipeline.
        """)

    with tab2:
        st.markdown("""
        ### 2. Domain-Specific Atmospheric Feature Engineering
        To empower the ML models with atmospheric physics, five derived features are engineered:
        
        * **Ventilation Index ($V_i$):**
          $$V_i = \\text{Wind Speed} \\times \\left(1 + \\frac{\\text{Temperature}}{50}\\right)$$
          Approximates planetary boundary layer dilution capability.
        
        * **Temperature-Humidity Stagnation Index ($S_i$):**
          $$S_i = \\left(\\frac{\\text{RH}}{100}\\right) \\times \\max(0, 35 - \\text{Wind Speed})$$
          Quantifies calm, high-moisture air trapping particulate matter.
        
        * **Rainfall Wet Scavenging Factor ($R_s$):**
          $$R_s = \\exp\\left(-\\frac{\\text{Rainfall}}{8.0}\\right)$$
          Models exponential particulate washout during precipitation events.
        
        * **Fine-to-Coarse Particulate Ratio ($PM_{ratio}$):**
          $$PM_{ratio} = \\frac{PM_{2.5}}{PM_{10} + 1e-6}$$
          Distinguishes combustion emissions from crustal dust resuspension.
        
        * **Combustion Pollutant Sum:**
          $$\\text{Combustion} = NO_2 + SO_2 + (CO \\times 10)$$
          Captures aggregate vehicular and industrial fossil fuel burn signals.
        """)

    with tab3:
        st.markdown("""
        ### 3. Model & Dataset Limitations
        * **Spatial Granularity:** Fixed station approximations; does not replace high-resolution computational fluid dynamics (CFD) micro-climate modeling within narrow urban street canyons.
        * **Sensor Latency:** Assumes hourly telemetry updates; real-world low-cost sensors may experience intermittent packet loss or telemetry latency during power grid fluctuations.
        * **Chemical Photochemistry:** Ground-level ozone formation is modeled via proxy interaction terms rather than complete chemical mechanism solvers (e.g., WRF-Chem).
        * **Decision Support Labeling:** System outputs are intended for advisory planning and resource allocation; they do not constitute statutory environmental compliance certificates.
        """)

    with tab4:
        st.markdown("""
        ### 4. Methodological Alignment & Evaluation Framework
        This project demonstrates core competencies across data engineering, predictive modeling, and ethical algorithmic governance:
        
        - **Model Architecture & Regression Benchmarking:**
          Evaluated and compared Linear Regression ($R^2 = 0.9402$), Random Forest ($R^2 = 0.9969$), and Gradient Boosting Regressor ($R^2 = 0.9970$).
        - **Model Explainability & Trust:**
          Integrated Tree Mean Decrease in Impurity (MDI), Permutation Importance, and local feature attribution to satisfy explainable AI requirements.
        - **Fairness, Environmental Justice & Ethical AI:**
          Formulated the empirical Fairness Gap ($+3.21$ AQI MAE disparity), auditing error imbalances to prevent AI systems from marginalizing data-sparse communities.
        """)
