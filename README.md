# Weather-Aware Air-Pollution Exposure Equity Analysis System for Decision Support

**Smart India Hackathon 2026 (SIH 2026) | Problem ID: SIH26082**  
**Course:** AI Foundations (Course Outcomes: CO3, CO4, CO5)  
**Role:** Second-Year B.Tech Computer Science & Engineering (AI Foundations Capstone)

---

## 🌟 Project Overview

The **Weather-Aware Air-Pollution Exposure Equity Analysis System** is an end-to-end, production-grade AI/ML framework designed to solve localized Air Quality Index (AQI) forecasting while auditing and mitigating **environmental exposure disparities**.

Conventional regional air quality dashboards provide black-box average predictions that conceal critical health exposure risks in sparsely monitored communities. This system couples supervised regression with **algorithmic fairness auditing**, **calibrated prediction uncertainty**, **transparent explainability**, and an **interactive public decision-support dashboard**.

```
                  ┌──────────────────────────────────────────────┐
                  │          Raw Environmental Telemetry         │
                  │ (Weather, Multi-Pollutants, Station Density) │
                  └──────────────────────┬───────────────────────┘
                                         ▼
                  ┌──────────────────────────────────────────────┐
                  │    Preprocessing & Domain Feature Eng.       │
                  │ (Ventilation, Humid Stagnation, Scavenging)  │
                  └──────────────────────┬───────────────────────┘
                                         ▼
                  ┌──────────────────────────────────────────────┐
                  │      Supervised Regression Modeling          │
                  │   (Gradient Boosting Champion: R² = 0.997)   │
                  └───────┬──────────────┬──────────────┬────────┘
                          │              │              │
                          ▼              ▼              ▼
                 ┌────────────────┐┌────────────┐┌──────────────┐
                 │ Fairness Audit ││ Explainable││  Calibrated  │
                 │  Fairness Gap: ││  AI (XAI)  ││ Uncertainty  │
                 │   +3.21 AQI    ││ Feature Imp││ Intervals &  │
                 │  (+96.8% err)  ││ Attrib.    ││ Conf. Engine │
                 └────────┬───────┘└─────┬──────┘└──────┬───────┘
                          │              │              │
                          └──────────────┼──────────────┘
                                         ▼
                  ┌──────────────────────────────────────────────┐
                  │     Interactive Streamlit Public Dashboard   │
                  │    6 Modular Pages for Citizens & Planners   │
                  └──────────────────────────────────────────────┘
```

---

## 🎯 Key Project Objectives & Measured Outcomes

| Objective | Target Course Outcome | Implementation & Measured Acceptance Criteria | Status |
| :--- | :--- | :--- | :--- |
| **Objective 1: Localized AQI Regression** | **CO3 (ML Pipelines)** | Gradient Boosting Regressor achieved **Test MAE = 4.82 AQI**, **Test RMSE = 6.77**, **$R^2 = 0.9970$**, and **5-Fold CV MAE = 4.92** on held-out test data without data leakage. | **PASSED** |
| **Objective 2: Fairness Evaluation** | **CO4 (Fairness & Evaluation)** | Audited performance across High, Medium, and Low monitoring density tiers. Discovered an empirical **Fairness Gap of +3.21 AQI units** (+96.87% relative error in sparse areas). | **PASSED** |
| **Objective 3: Public Decision Dashboard** | **CO5 (Responsible AI & UX)** | 6-page interactive Streamlit dashboard featuring calibrated prediction intervals (90%/95%), a 4-pillar Data Confidence Indicator (0–100%), and XAI. | **PASSED** |

---

## 📁 Project Directory Structure

```text
Air_Pollution_Equity_System/
├── app.py                             # Main Streamlit Dashboard Application
├── config.py                          # Global Configuration, Constants & Breakpoints
├── requirements.txt                   # Complete Python Dependencies List
├── README.md                          # Comprehensive Execution & Setup Guide
│
├── data/
│   ├── raw/
│   │   └── environmental_data.csv     # 3,000 Multi-Pollutant & Meteorological Records
│   ├── processed/
│   │   ├── cleaned_data.csv           # Preprocessed & Feature-Engineered Dataset
│   │   └── test_evaluation_data.csv   # Held-Out Test Predictions for Fairness Auditing
│   └── README.md                      # Detailed Data Dictionary & Metadata
│
├── models/
│   ├── best_model.pkl                 # Fitted Champion Model (Gradient Boosting Regressor)
│   ├── preprocessor.pkl               # Fitted ColumnTransformer (StandardScaler + OneHotEncoder)
│   └── model_metadata.json            # Model Specifications, Hyperparameters & Metrics
│
├── notebooks/
│   └── exploratory_data_analysis.ipynb # Interactive Jupyter Notebook for EDA & Correlations
│
├── src/
│   ├── __init__.py
│   ├── generate_data.py               # Atmospheric & Microclimate Simulation Generator
│   ├── data_preprocessing.py          # Data Validation, Median Imputation & Clamping
│   ├── feature_engineering.py         # Ventilation, Humid Inversion & Scavenging Features
│   ├── train_model.py                 # Multi-Model Benchmark & Pipeline Serialization
│   ├── evaluate_model.py              # Regression Diagnostics & Residual Figures
│   ├── fairness_analysis.py           # Group-Wise Fairness Auditing & Gap Calculation
│   ├── explainability.py              # Tree Importance & Permutation XAI
│   ├── uncertainty.py                 # Calibrated Residual Intervals & Confidence Engine
│   └── prediction.py                  # Unified Production Inference Service
│
├── dashboard/
│   ├── __init__.py
│   ├── home.py                        # Page 1: City-Wide Overview & Sensor Map
│   ├── prediction_page.py             # Page 2: Localized Predictor with Intervals
│   ├── fairness_page.py               # Page 3: Environmental Justice & Equity Auditing
│   ├── explainability_page.py         # Page 4: Feature Importance & XAI Simulator
│   ├── performance_page.py            # Page 5: Model Comparison & Residual Plots
│   └── methodology_page.py            # Page 6: CPCB Standards, Formulas & Ethics
│
├── reports/
│   ├── figures/
│   │   ├── model_comparison.png       # 3-Way Model Benchmark Chart
│   │   ├── actual_vs_predicted.png    # 1:1 Identity Scatter Plot
│   │   ├── residual_plot.png          # Residual Distribution & Homoscedasticity Plot
│   │   ├── fairness_mae_comparison.png# Group-Wise Error Disparity Bar Chart
│   │   ├── error_distribution_by_group.png # Error Boxplots by Monitoring Tier
│   │   └── feature_importance.png     # Global Relative Importance Chart
│   ├── model_metrics.json             # Cross-Validation & Test Error Metrics
│   └── fairness_metrics.json          # Fairness Gap & Group Statistics
│
├── tests/
│   ├── __init__.py
│   ├── test_preprocessing.py          # Unit Tests for Preprocessing & Cleanliness
│   ├── test_prediction.py             # Unit Tests for Inference & Uncertainty Bounds
│   └── test_fairness.py               # Unit Tests for Fairness Gap Calculations
│
├── documentation/
│   ├── project_report.md              # Complete 27-Section Academic Capstone Report
│   ├── architecture.md                # Component-Level System Architecture Specification
│   └── methodology.md                 # Complete Mathematical & Physical Formulations
│
└── presentation/
    ├── generate_presentation.py       # Programmatic PowerPoint Generation Script
    └── project_presentation.pptx      # Professional 14-Slide Presentation Deck
```

---

## 🚀 Step-by-Step Execution Guide (Windows & VS Code)

### Step 1: Open Terminal in VS Code
Open VS Code, press ``Ctrl + ` `` to open the integrated PowerShell terminal, and navigate to the project directory:
```powershell
cd "d:\AI project\Air_Pollution_Equity_System"
```

### Step 2: Install Required Dependencies
Ensure your Python environment has the necessary packages installed:
```powershell
py -3.13 -m pip install -r requirements.txt
```

### Step 3: Generate Dataset and Run Preprocessing Pipeline
Generate the environmental simulation benchmark and execute the domain feature engineering pipeline:
```powershell
py -3.13 src/generate_data.py
py -3.13 src/feature_engineering.py
```

### Step 4: Train Regression Models and Generate Evaluation Charts
Train Linear Regression, Random Forest, and Gradient Boosting models, select the champion predictor, and generate diagnostic figures:
```powershell
py -3.13 src/train_model.py
py -3.13 src/evaluate_model.py
```

### Step 5: Execute Fairness Auditing and Explainability Pipelines
Audit model error across monitoring density strata, calculate the Fairness Gap, and export feature importance plots:
```powershell
py -3.13 src/fairness_analysis.py
py -3.13 src/explainability.py
```

### Step 6: Run Automated Quality Assurance Tests (Pytest)
Run the automated test suite to verify 100% test pass rate:
```powershell
py -3.13 -m pytest tests/ -v
```
*(Expected output: 8 passed in ~8 seconds)*

### Step 7: Launch the Interactive Streamlit Dashboard
Launch the web-based decision-support application:
```powershell
py -3.13 -m streamlit run app.py
```
Open your web browser and navigate to:
```
http://localhost:8501
```

---

## 📊 Summary of Experimental Results

### 1. Algorithm Benchmarking (Objective 1)
- **Linear Regression:** Test MAE = 23.80 | Test RMSE = 30.68 | $R^2 = 0.9402$
- **Random Forest Regressor:** Test MAE = 4.87 | Test RMSE = 6.84 | $R^2 = 0.9969$
- **Gradient Boosting Regressor (Champion):** **Test MAE = 4.82** | **Test RMSE = 6.77** | **$R^2 = 0.9970$** | **5-Fold CV MAE = 4.92**

### 2. Environmental Fairness Auditing (Objective 2)
- **High-Monitoring Density ($\ge 3.5$ stn/$km^2$):** MAE = **3.31 AQI units** ($n = 200$)
- **Medium-Monitoring Density ($1.5 - 3.0$ stn/$km^2$):** MAE = **4.62 AQI units** ($n = 200$)
- **Low-Monitoring Density ($\le 1.0$ stn/$km^2$):** MAE = **6.52 AQI units** ($n = 200$)
- **Empirical Fairness Gap ($\text{MAE}_{\text{Low}} - \text{MAE}_{\text{High}}$):** **+3.21 AQI units (+96.87% relative disparity)**.

### 3. Key Explanatory Drivers (Objective 3)
1. **$PM_{2.5}$ Concentration:** 79.91% relative importance weight.
2. **$PM_{10}$ Concentration:** 19.89% relative importance weight.
3. **Meteorological Interactions:** Ventilation Index and Rain Scavenging actively suppress particulate accumulation.

---

## 🏛️ Responsible AI & Environmental Justice Disclaimer

> [!IMPORTANT]
> This framework demonstrates how algorithmic fairness auditing can reveal hidden information inequalities in public health telemetry. The current operational model utilizes a high-fidelity synthetic atmospheric benchmark calibrated to Indian CPCB standards to ensure reproducible experimentation. In live civic deployments, machine learning predictions must complement, rather than substitute, statutory continuous reference monitoring stations (CAAQMS).
