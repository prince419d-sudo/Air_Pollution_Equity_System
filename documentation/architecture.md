# System Architecture Documentation

**Project Title:** Weather-Aware Air-Pollution Exposure Equity Analysis System for Decision Support  
**Problem ID:** SIH26082 | **Course:** AI Foundations (CO3, CO4, CO5)  
**System Version:** 1.0.0 (Production-Ready Academic Implementation)

---

## 1. High-Level Modular Architecture

The application implements a strict **7-Layer Modular Architecture** adhering to software engineering clean-code principles, decoupling data processing, machine learning regression, fairness auditing, and UI rendering.

```mermaid
flowchart TD
    subgraph L1["Layer 1: Data Acquisition & Storage"]
        D1[Raw Environmental Observations<br/>3,000 samples / 12 localities]
        D2[Locality Metadata & Monitoring Density Tiers]
    end

    subgraph L2["Layer 2: Preprocessing & Feature Engineering"]
        P1[Missing Value Imputation: Median]
        P2[Duplicate Removal & Outlier Clamping]
        P3[Domain Derived Features:<br/>Ventilation Index, Stagnation Index,<br/>Wet Scavenging, Particulate Ratios]
        P4[ColumnTransformer: StandardScaler + OneHotEncoder]
    end

    subgraph L3["Layer 3: Supervised Regression Pipeline"]
        M1[Stratified 80/20 Train-Test Split]
        M2[Multi-Algorithm Benchmarking:<br/>Linear Regression vs. Random Forest vs. Gradient Boosting]
        M3[5-Fold Cross-Validation on Train Split]
        M4[(Serialized Model Artifacts:<br/>best_model.pkl, preprocessor.pkl)]
    end

    subgraph L4["Layer 4: Fairness & Equity Auditing"]
        F1[Stratification: High, Medium, Low Sensor Density Groups]
        F2[Group Metrics: MAE, RMSE, Bias, Dispersion]
        F3["Fairness Gap: MAE(Low) - MAE(High) = +3.21 AQI"]
        F4[Environmental Justice Policy Assessment]
    end

    subgraph L5["Layer 5: Explainable AI (XAI)"]
        X1[Tree Feature Importance: Gini Impurity Decrease]
        X2[Model-Agnostic Permutation Importance]
        X3[Contextual Plain-Language Attributions]
    end

    subgraph L6["Layer 6: Uncertainty & Confidence Engine"]
        U1[Calibrated Residual Prediction Intervals: 90% & 95%]
        U2[4-Pillar Composite Data Confidence Indicator: 0–100%]
    end

    subgraph L7["Layer 7: Interactive Decision Support Dashboard"]
        UI1[Home: Overview & Sensor Coverage Map]
        UI2[Prediction: Localized AQI + Intervals + Health Alerts]
        UI3[Fairness: Disparity Analytics & Equity Insights]
        UI4[Explainability: Feature Importance & Sensitivity Tool]
        UI5[Performance: Residual Diagnostics & Model Comparison]
        UI6[Methodology: CPCB Formulas, Limitations, Ethics]
    end

    L1 --> L2 --> L3
    L3 --> L4
    L3 --> L5
    L3 --> L6
    L4 --> L7
    L5 --> L7
    L6 --> L7
```

---

## 2. Component-Level Specification

### Layer 1: Data Acquisition Layer (`src/generate_data.py`)
- Simulates realistic meteorological seasonality (diurnal solar cycles, seasonal cold winter inversions) and multi-pollutant dispersion dynamics across 12 urban localities.
- Stratifies localities into three monitoring tiers:
  - **High Density** ($\ge 3.5$ stations/$km^2$): dense telemetry grids, low measurement variance.
  - **Medium Density** ($1.5 - 3.0$ stations/$km^2$): standard urban telemetry coverage.
  - **Low Density** ($\le 1.0$ stations/$km^2$): peri-urban edges and informal settlements with sparse sensors and elevated spatial uncertainty.

### Layer 2: Preprocessing & Feature Engineering (`src/data_preprocessing.py`, `src/feature_engineering.py`)
- Enforces strict non-negative physical boundary conditions for chemical pollutant concentrations.
- Imputes missing parameters using median values derived exclusively from historical telemetry.
- Derives atmospheric physical features:
  - **Ventilation Index:** Boundary layer dilution proxy.
  - **Temperature-Humidity Index:** Aerosol stagnation and hygroscopic growth proxy.
  - **Rain Scavenging Factor:** Exponential wet deposition washout function.
  - **Particulate Ratio ($PM_{2.5}/PM_{10}$):** Distinguishes combustion soot from coarse dust.
- Builds an encapsulated `ColumnTransformer` that standardizes continuous variables and one-hot encodes categorical tiers without data leakage.

### Layer 3: Machine Learning Layer (`src/train_model.py`, `src/evaluate_model.py`)
- Evaluates three candidate regression models:
  1. Ordinary Least Squares Linear Regression
  2. Random Forest Regressor (120 trees, max depth 14)
  3. Gradient Boosting Regressor (120 estimators, learning rate 0.08, max depth 5)
- Automated selection selects the model minimizing out-of-sample Test MAE.
- Serializes fitted pipeline artifacts into `models/`.

### Layer 4: Fairness Evaluation Layer (`src/fairness_analysis.py`)
- Partitions held-out test predictions into the three monitoring strata.
- Calculates group-level error statistics (MAE, RMSE, Mean Error Bias, Median Error).
- Computes the empirical **Fairness Gap**:
  $$\text{Fairness Gap} = \text{MAE}_{\text{Low}} - \text{MAE}_{\text{High}}$$
- Generates JSON summary artifacts and visualization figures.

### Layer 5: Explainable AI Layer (`src/explainability.py`)
- Derives model-native Gini feature importances and test set permutation importances.
- Generates transparent natural language diagnostic statements explaining why an AQI forecast is elevated.

### Layer 6: Uncertainty Estimation Layer (`src/uncertainty.py`)
- Calibrates empirical error quantiles on held-out validation residuals to construct non-parametric prediction intervals.
- Distinguishes statistical uncertainty from physical sensor density by constructing a 4-pillar composite Data Confidence score.

### Layer 7: Interactive Dashboard Layer (`app.py`, `dashboard/`)
- Multi-page Streamlit application providing responsive, interactive controls, interactive Plotly charts, and actionable policy guidance for public health and environmental decision-makers.
