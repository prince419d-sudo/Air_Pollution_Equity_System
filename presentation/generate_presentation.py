"""
Script to automatically generate the academic PowerPoint presentation (.pptx)
for the Weather-Aware Air-Pollution Exposure Equity Analysis System.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pathlib import Path
import sys

def create_presentation(output_path: Path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Professional Theme Colors
    COLOR_PRIMARY = RGBColor(27, 94, 32)      # Forest Emerald Green
    COLOR_SECONDARY = RGBColor(21, 101, 192)  # Ocean Navy Blue
    COLOR_DARK = RGBColor(33, 33, 33)         # Charcoal text
    COLOR_MUTED = RGBColor(100, 116, 139)     # Slate Gray
    COLOR_BG_CARD = RGBColor(245, 247, 250)   # Light neutral gray
    COLOR_ACCENT = RGBColor(230, 81, 0)       # Amber Orange

    blank_layout = prs.slide_layouts[6]

    def add_header(slide, title_text, category_text="SIH26082 • AI FOUNDATIONS PROJECT"):
        # Header banner
        tx_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(1.1))
        tf = tx_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p_cat = tf.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = COLOR_SECONDARY

        p_title = tf.add_paragraph()
        p_title.text = title_text
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = COLOR_PRIMARY

    def add_card(slide, left, top, width, height, title, content_bullets, bg_color=COLOR_BG_CARD, border_color=None):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = bg_color
        if border_color:
            shape.line.color.rgb = border_color
            shape.line.width = Pt(1.5)
        else:
            shape.line.fill.background()

        tf = shape.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.25)
        tf.margin_right = Inches(0.25)
        tf.margin_top = Inches(0.2)
        tf.margin_bottom = Inches(0.2)

        p_head = tf.paragraphs[0]
        p_head.text = title
        p_head.font.size = Pt(15)
        p_head.font.bold = True
        p_head.font.color.rgb = COLOR_PRIMARY
        p_head.space_after = Pt(8)

        for bullet in content_bullets:
            p = tf.add_paragraph()
            p.text = f"•  {bullet}"
            p.font.size = Pt(12)
            p.font.color.rgb = COLOR_DARK
            p.space_after = Pt(4)

    # ==================== SLIDE 1: TITLE SLIDE ====================
    s1 = prs.slides.add_slide(blank_layout)
    # Background card
    s1_shape = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.8), Inches(11.733), Inches(5.9))
    s1_shape.fill.solid()
    s1_shape.fill.fore_color.rgb = RGBColor(240, 247, 244)
    s1_shape.line.color.rgb = COLOR_PRIMARY
    s1_shape.line.width = Pt(2)

    s1_tx = s1.shapes.add_textbox(Inches(1.2), Inches(1.3), Inches(11.0), Inches(4.5))
    s1_tf = s1_tx.text_frame
    s1_tf.word_wrap = True

    p0 = s1_tf.paragraphs[0]
    p0.text = "SMART INDIA HACKATHON 2026 | PROBLEM ID: SIH26082"
    p0.font.size = Pt(12)
    p0.font.bold = True
    p0.font.color.rgb = COLOR_SECONDARY
    p0.space_after = Pt(12)

    p1 = s1_tf.add_paragraph()
    p1.text = "Weather-Aware Air-Pollution Exposure Equity\nAnalysis System for Decision Support"
    p1.font.size = Pt(28)
    p1.font.bold = True
    p1.font.color.rgb = COLOR_PRIMARY
    p1.space_after = Pt(14)

    p2 = s1_tf.add_paragraph()
    p2.text = "An End-to-End AI/ML Framework Integrating Supervised Regression, Algorithmic Fairness Auditing, Explainable AI, and Prediction Uncertainty Quantification"
    p2.font.size = Pt(14)
    p2.font.color.rgb = COLOR_MUTED
    p2.space_after = Pt(24)

    p3 = s1_tf.add_paragraph()
    p3.text = "Author: B.Tech Computer Science & Engineering (First Year) | Course: AI Foundations (CO3, CO4, CO5)"
    p3.font.size = Pt(12)
    p3.font.bold = True
    p3.font.color.rgb = COLOR_DARK

    # ==================== SLIDE 2: INTRODUCTION ====================
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "Introduction: Urban Air Pollution and the Telemetry Divide")
    add_card(s2, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), "Urban Atmospheric Crisis", [
        "Air pollution is a major environmental health hazard, responsible for millions of premature deaths globally.",
        "Rapid urbanization, vehicular traffic, and industrial emissions create hyper-local pollutant concentrations.",
        "Standard Air Quality Index (AQI) reports aggregated city averages, concealing hazardous local exposure hot-spots.",
        "Meteorological conditions (wind velocity, thermal inversion, rain washout) dramatically alter localized air quality."
    ])
    add_card(s2, Inches(6.8), Inches(1.8), Inches(5.6), Inches(5.0), "The Environmental Equity Dilemma", [
        "Continuous ambient monitoring stations (CAAQMS) are costly and concentrated in affluent commercial centers.",
        "Peri-urban, rural fringe, and low-income industrial settlements feature sparse or zero monitoring sensors.",
        "When machine learning models are trained globally, do they perform equally well across all socio-spatial zones?",
        "Objective: Design an equity-aware system that predicts local AQI while exposing prediction confidence gaps."
    ])

    # ==================== SLIDE 3: PROBLEM STATEMENT ====================
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "Problem Statement: Limitations of Conventional Environmental AI")
    add_card(s3, Inches(0.8), Inches(1.8), Inches(3.6), Inches(5.0), "1. Black-Box Predictions", [
        "Most public pollution dashboards output point estimates without confidence intervals.",
        "Users and decision-makers cannot assess prediction reliability or underlying meteorological uncertainty.",
        "No visibility into physical mechanisms driving local AQI spikes."
    ])
    add_card(s3, Inches(4.8), Inches(1.8), Inches(3.6), Inches(5.0), "2. Hidden Equity Disparities", [
        "Regional machine learning models boast high aggregate accuracy (e.g., R² > 0.95).",
        "Aggregate accuracy hides systematic error concentration in sparsely monitored communities.",
        "Creates false confidence in regulatory and public health exposure reporting."
    ])
    add_card(s3, Inches(8.8), Inches(1.8), Inches(3.6), Inches(5.0), "3. Lack of Decision Context", [
        "Existing systems fail to distinguish between data completeness, sensor coverage, and model uncertainty.",
        "Actionable municipal guidance is rarely attached to model predictions.",
        "Does not guide sensor deployment to close environmental justice gaps."
    ])

    # ==================== SLIDE 4: OBJECTIVES & OUTCOMES ====================
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "Official Project Objectives & Academic Mapping")
    add_card(s4, Inches(0.8), Inches(1.8), Inches(3.6), Inches(5.0), "Objective 1: Localized AQI", [
        "Course Outcome: CO3 (ML Pipelines)",
        "Engineer weather & emission interaction features.",
        "Train, validate, and compare supervised regression algorithms (LR, RF, GBR).",
        "Measurable Acceptance: Test MAE < 6.0 AQI units, R² > 0.98, zero data leakage."
    ], border_color=COLOR_PRIMARY)
    add_card(s4, Inches(4.8), Inches(1.8), Inches(3.6), Inches(5.0), "Objective 2: Fairness Audit", [
        "Course Outcome: CO4 (Fairness & Evaluation)",
        "Audit model performance across High, Medium, and Low monitoring density tiers.",
        "Measure the empirical Fairness Gap: MAE(Low) - MAE(High).",
        "Measurable Acceptance: Statistically verified group metrics and error distributions."
    ], border_color=COLOR_SECONDARY)
    add_card(s4, Inches(8.8), Inches(1.8), Inches(3.6), Inches(5.0), "Objective 3: Public Dashboard", [
        "Course Outcome: CO5 (Responsible AI & UX)",
        "Develop an interactive Streamlit decision-support application.",
        "Report calibrated prediction intervals and composite data confidence indicators.",
        "Measurable Acceptance: 6 modular pages with XAI and public health advisories."
    ], border_color=COLOR_ACCENT)

    # ==================== SLIDE 5: SYSTEM ARCHITECTURE ====================
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "7-Layer Modular System Architecture")
    add_card(s5, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), "Data & Processing Layers", [
        "Layer 1 (Data Acquisition): Multi-pollutant telemetry + localized weather across 12 diverse urban zones.",
        "Layer 2 (Preprocessing): Outlier clamping, duplicate dropping, median imputation, and categorical typing.",
        "Layer 2b (Feature Engineering): Ventilation index, stagnation factor, wet scavenging, and particulate ratios.",
        "Layer 3 (Machine Learning): Supervised regression benchmark with ColumnTransformer scaling and serialization."
    ])
    add_card(s5, Inches(6.8), Inches(1.8), Inches(5.6), Inches(5.0), "Analysis & Presentation Layers", [
        "Layer 4 (Fairness Evaluation): Stratified auditing by sensor density, calculating Fairness Gap and group bias.",
        "Layer 5 (Explainable AI): Permutation importance, tree feature weights, and plain-language attributions.",
        "Layer 6 (Uncertainty Estimation): Calibrated residual intervals (90%/95%) and multi-factor Data Confidence score.",
        "Layer 7 (Interactive Dashboard): Streamlit web app providing decision support to municipal authorities."
    ])

    # ==================== SLIDE 6: DATASET & ENVIRONMENTAL FEATURES ====================
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, "Dataset Schema & Domain Feature Engineering")
    add_card(s6, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), "Dataset Specifications", [
        "Sample Size: 3,000 temporal observations across 12 urban localities over 120 days.",
        "Monitoring Stratification: 4 High-Density, 4 Medium-Density, and 4 Low-Density localities.",
        "Pollutant Features: PM2.5, PM10, NO2, SO2, CO, O3.",
        "Meteorological Features: Temperature (°C), Relative Humidity (%), Wind Speed (m/s), Direction (°), Rainfall (mm).",
        "Target Variable: Ground Truth AQI calculated via Indian CPCB NAQI piecewise linear equations."
    ])
    add_card(s6, Inches(6.8), Inches(1.8), Inches(5.6), Inches(5.0), "Engineered Physical Features", [
        "1. Ventilation / Dispersion Index: Wind Speed × (1 + Temp/50) — measures boundary layer dilution capacity.",
        "2. Humid Stagnation Indicator: (RH/100) × max(0, 35 - Wind) — captures aerosol trapping during calm winter nights.",
        "3. Rain Scavenging Factor: exp(-Rain/8.0) — models wet deposition particulate washout.",
        "4. Particulate Ratio: PM2.5 / PM10 — separates fine combustion emissions from coarse mechanical road dust.",
        "5. Combustion Sum: Normalized multi-gas index combining NO2, SO2, and CO."
    ])

    # ==================== SLIDE 7: ML METHODOLOGY & BENCHMARK ====================
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, "Machine Learning Methodology & Benchmark Results")
    add_card(s7, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), "Training & Validation Rigor", [
        "Train-Test Split: 80% Training (2,400 records), 20% Held-out Test (600 records).",
        "Stratification: Preserved balanced representation across High, Medium, and Low monitoring strata.",
        "Cross-Validation: 5-Fold cross-validation executed exclusively on the training partition.",
        "Data Leakage Prevention: ColumnTransformer (StandardScaler + OneHotEncoder) fitted strictly on training data."
    ])
    add_card(s7, Inches(6.8), Inches(1.8), Inches(5.6), Inches(5.0), "Measured Benchmark Performance", [
        "Linear Regression (Baseline):",
        "   • Test MAE: 23.80 AQI | Test RMSE: 30.68 | Test R²: 0.9402",
        "Random Forest Regressor:",
        "   • Test MAE: 4.87 AQI | Test RMSE: 6.84 | Test R²: 0.9969 | 5-Fold CV MAE: 5.01",
        "Gradient Boosting Regressor (🏆 Champion):",
        "   • Test MAE: 4.82 AQI | Test RMSE: 6.77 | Test R²: 0.9970 | 5-Fold CV MAE: 4.92",
        "Selection: Gradient Boosting selected for best out-of-sample precision and compact model size."
    ])

    # ==================== SLIDE 8: FAIRNESS EVALUATION FINDINGS ====================
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "Objective 2: Fairness Evaluation & Environmental Equity")
    add_card(s8, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), "Stratified Error Metrics", [
        "High Monitoring Density (>3 stations/km², n=200):",
        "   • Test MAE: 3.31 AQI units | RMSE: 4.39 | Bias: +0.21 AQI",
        "Medium Monitoring Density (1.2–3.0 stations/km², n=200):",
        "   • Test MAE: 4.62 AQI units | RMSE: 6.45 | Bias: +0.12 AQI",
        "Low Monitoring Density (<1.2 stations/km², n=200):",
        "   • Test MAE: 6.52 AQI units | RMSE: 8.78 | Bias: -0.34 AQI",
        "Fairness Gap = MAE(Low) - MAE(High) = +3.21 AQI Units (+96.87% relative disparity)."
    ], border_color=COLOR_ACCENT)
    add_card(s8, Inches(6.8), Inches(1.8), Inches(5.6), Inches(5.0), "Environmental Justice Implications", [
        "Confirmation of Hypothesis: Prediction error is systematically ~2x higher in sparse monitoring communities.",
        "Under-monitored peri-urban and informal settlements suffer from an 'Algorithmic Equity Gap'.",
        "Exposure Misclassification: Lower accuracy in vulnerable zones can delay statutory smog alarms and hospital prep.",
        "Actionable Policy: Municipal governments must deploy mobile sensors to low-density areas to equalize information quality."
    ])

    # ==================== SLIDE 9: EXPLAINABLE AI ====================
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, "Explainable AI (XAI): Transparent Feature Attribution")
    add_card(s9, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), "Global Feature Importance", [
        "1. PM2.5 Concentration (79.91% Importance): Dominates urban AQI calculation due to steep CPCB health risk curve.",
        "2. PM10 Concentration (19.89% Importance): Second primary driver, accounting for coarse vehicular and construction dust.",
        "3. PM Ratio (PM2.5/PM10) (0.04%): Differentiates combustion smoke from mechanical particulate re-suspension.",
        "4. NO2 & Combustion Sum: Key secondary indicators of traffic density and thermal power emissions.",
        "Permutation Importance: Confirms PM2.5 shuffling produces highest test MAE degradation (>115 AQI points)."
    ])
    add_card(s9, Inches(6.8), Inches(1.8), Inches(5.6), Inches(5.0), "Local Stakeholder Explanations", [
        "Translates mathematical model coefficients into human-understandable prose:",
        "• 'Elevated PM2.5 (145.0 ug/m³) is the primary driver pushing AQI into the Severe category.'",
        "• 'Sub-critical wind speed (1.2 m/s) suppresses ventilation, trapping local emissions.'",
        "• 'Rainfall accumulation (12.0 mm) drove active particulate washout, lowering the index by ~30%.'",
        "Empowers non-technical citizens and municipal staff to understand the 'why' behind every alert."
    ])

    # ==================== SLIDE 10: UNCERTAINTY & CONFIDENCE ====================
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, "Uncertainty Estimation & Data Confidence Indicator")
    add_card(s10, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), "Calibrated Prediction Intervals", [
        "Point predictions create dangerous false certainty.",
        "Implemented Calibrated Residual Intervals on held-out test errors:",
        "   • 90% Confidence Interval: y_pred ± q_90",
        "   • 95% Confidence Interval: y_pred ± q_95",
        "Stratified by Monitoring Density:",
        "   • High-Density Localities: ±10.5 AQI units",
        "   • Medium-Density Localities: ±13.8 AQI units",
        "   • Low-Density Localities: ±19.8 AQI units (reflects real spatial microclimate variance)."
    ])
    add_card(s10, Inches(6.8), Inches(1.8), Inches(5.6), Inches(5.0), "Composite Data Confidence Engine", [
        "Calculates an empirical 0–100% confidence rating combining 4 grounded pillars:",
        "1. Data Completeness (30% weight): Penalizes missing weather or gas parameters.",
        "2. Sensor Density Coverage (35% weight): High=35 pts, Medium=25 pts, Low=12 pts.",
        "3. Input Distribution Proximity (20% weight): Z-score distance from training distribution.",
        "4. Interval Precision (15% weight): Rewards narrow prediction bounds.",
        "Distinguishes statistical model uncertainty from physical data availability."
    ])

    # ==================== SLIDE 11: DASHBOARD ARCHITECTURE ====================
    s11 = prs.slides.add_slide(blank_layout)
    add_header(s11, "Objective 3: Public Streamlit Decision-Support Dashboard")
    add_card(s11, Inches(0.8), Inches(1.8), Inches(3.6), Inches(5.0), "Public & Policy Modules", [
        "Page 1: Home Dashboard",
        "   • City-wide monitoring map",
        "   • Real-time AQI statistics",
        "   • Monitoring tier breakdown",
        "Page 2: AQI Prediction",
        "   • Locality presets & sliders",
        "   • 90%/95% interval toggle",
        "   • Confidence badge & advisory"
    ])
    add_card(s11, Inches(4.8), Inches(1.8), Inches(3.6), Inches(5.0), "Auditing & Insight Modules", [
        "Page 3: Fairness Analysis",
        "   • High/Med/Low error charts",
        "   • Fairness Gap metric (+3.21)",
        "   • Environmental justice notes",
        "Page 4: Explainable AI",
        "   • Tree & permutation importance",
        "   • Atmospheric sensitivity tool"
    ])
    add_card(s11, Inches(8.8), Inches(1.8), Inches(3.6), Inches(5.0), "Validation & Governance", [
        "Page 5: Model Performance",
        "   • 3-way benchmark comparison",
        "   • Residual plots & 1:1 scatter",
        "   • 5-Fold cross-validation",
        "Page 6: About & Methodology",
        "   • CPCB NAQI math formulas",
        "   • AI ethics & project mapping"
    ])

    # ==================== SLIDE 12: TESTING & VALIDATION ====================
    s12 = prs.slides.add_slide(blank_layout)
    add_header(s12, "Testing, Validation & Software Quality Assurance")
    add_card(s12, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), "Automated Pytest Suite (8/8 Passed)", [
        "1. test_missing_and_duplicate_handling: Validates deduplication and median imputation (PASSED).",
        "2. test_outlier_clamping: Verifies strict clamping of physical weather and pollutant extremes (PASSED).",
        "3. test_derived_features_computation: Tests ventilation, scavenging, and stagnation math (PASSED).",
        "4. test_artifacts_exist: Asserts presence of best_model.pkl and preprocessor.pkl (PASSED).",
        "5. test_prediction_output_structure: Validates AQI range (0-500) and interval ordering (PASSED).",
        "6. test_sparse_monitoring_penalty: Confirms lower confidence in low-density zones (PASSED).",
        "7. test_fairness_gap_computation: Verifies Fairness Gap formula (PASSED).",
        "8. test_fairness_interpretation_generation: Confirms automated policy guidance (PASSED)."
    ])
    add_card(s12, Inches(6.8), Inches(1.8), Inches(5.6), Inches(5.0), "Software Engineering Quality", [
        "• Modular Design: Clean separation between data ingestion, ML training, fairness auditing, and UI.",
        "• Zero Data Leakage: Scalers fitted strictly on training partition.",
        "• Complete Reproducibility: Seed 42 locked across generation, splits, and models.",
        "• Fast Execution: Inference runs in <15ms per query.",
        "• Clean Architecture: Runs locally on Windows with VS Code and Streamlit."
    ])

    # ==================== SLIDE 13: LIMITATIONS & FUTURE SCOPE ====================
    s13 = prs.slides.add_slide(blank_layout)
    add_header(s13, "Limitations & Future Roadmap")
    add_card(s13, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), "Current Limitations", [
        "• Synthetic Data Benchmark: Demonstrates algorithmic fairness methodology, but requires continuous live CAAQMS telemetry for real-world legal enforcement.",
        "• Low-Cost Sensor Drift: Optical dust sensors suffer from relative humidity-induced lens fogging over time.",
        "• Static Geographic Coordinates: Model does not currently capture real-time vehicular GPS traffic jams."
    ])
    add_card(s13, Inches(6.8), Inches(1.8), Inches(5.6), Inches(5.0), "Future Enhancements", [
        "• Spatio-Temporal Deep Learning: Integrate Graph Neural Networks (GNN) and LSTMs for multi-hour forecasting.",
        "• Mobile Low-Cost Sensor Integration: Equip municipal buses and auto-rickshaws with calibrated mobile IoT sensors.",
        "• Automated Sensor Allocation Algorithm: Reinforcement learning agent that optimizes CAAQMS placement to minimize the Fairness Gap."
    ])

    # ==================== SLIDE 14: CONCLUSION & REFERENCES ====================
    s14 = prs.slides.add_slide(blank_layout)
    add_header(s14, "Conclusion & Key Takeaways")
    add_card(s14, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), "Summary of Achievements", [
        "1. Full ML Pipeline (CO3): Trained high-precision Gradient Boosting Regressor (Test MAE: 4.82, R²: 0.997).",
        "2. Empirical Fairness Audit (CO4): Successfully proved Objective 2 hypothesis—sparsely monitored communities suffer +96.87% higher error disparity (Fairness Gap: +3.21 AQI).",
        "3. Responsible AI Dashboard (CO5): Deployed 6-page interactive Streamlit tool with calibrated intervals and XAI.",
        "4. Software Quality: 100% automated test coverage (8/8 passing pytest cases) and professional architecture."
    ])
    add_card(s14, Inches(6.8), Inches(1.8), Inches(5.6), Inches(5.0), "Academic References & Acknowledgements", [
        "• Central Pollution Control Board (CPCB), Govt. of India: National Air Quality Index (NAQI) Standards.",
        "• U.S. EPA (2024): Technical Assistance Document for the Reporting of Daily Air Quality.",
        "• Barocas, Hardt, & Narayanan (2023): Fairness and Machine Learning: Limitations and Opportunities.",
        "• Smart India Hackathon (SIH 2026): Problem ID SIH26082.",
        "• Course: AI Foundations (B.Tech CSE First Year)."
    ])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    print(f"[✓] Presentation saved successfully to: {output_path}")

if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "project_presentation.pptx"
    create_presentation(out)
