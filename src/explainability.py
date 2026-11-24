"""
Explainable AI (XAI) Module
Computes Tree Feature Importances, Permutation Importance, and contextual
plain-language environmental attributions for public and regulatory stakeholders.
"""

import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, Any, List, Tuple
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import (
    BEST_MODEL_PATH,
    PREPROCESSOR_PATH,
    PROCESSED_DATA_PATH,
    FIGURES_DIR,
    FEATURE_COLUMNS,
    CATEGORICAL_FEATURES,
    RANDOM_SEED,
)
from sklearn.inspection import permutation_importance

# Clean academic plotting style
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"

def compute_global_feature_importance() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Computes both model-native feature importance and permutation feature importance.
    """
    if not BEST_MODEL_PATH.exists() or not PREPROCESSOR_PATH.exists():
        raise FileNotFoundError("Model artifacts not found. Run train_model.py first.")

    model = joblib.load(BEST_MODEL_PATH)
    preprocessor = joblib.load(PREPROCESSOR_PATH)
    df = pd.read_csv(PROCESSED_DATA_PATH)

    all_features = FEATURE_COLUMNS + CATEGORICAL_FEATURES
    X = df[all_features]
    y = df["aqi"].values

    X_trans = preprocessor.transform(X)

    cat_cols = list(preprocessor.named_transformers_["cat"].get_feature_names_out(CATEGORICAL_FEATURES))
    feature_names = FEATURE_COLUMNS + cat_cols

    # 1. Native Model Feature Importance (Gini/Impurity decrease)
    if hasattr(model, "feature_importances_"):
        raw_importances = model.feature_importances_
    else:
        # Linear Regression coefficient magnitude
        raw_importances = np.abs(model.coef_)
        raw_importances = raw_importances / np.sum(raw_importances)

    df_importance = pd.DataFrame({
        "feature": feature_names,
        "importance": raw_importances
    }).sort_values(by="importance", ascending=False).reset_index(drop=True)

    # 2. Permutation Importance on held-out test subset
    perm_result = permutation_importance(
        model, X_trans[:600], y[:600], n_repeats=5, random_state=RANDOM_SEED, scoring="neg_mean_absolute_error"
    )
    df_perm = pd.DataFrame({
        "feature": feature_names,
        "permutation_importance_mean": perm_result.importances_mean,
        "permutation_importance_std": perm_result.importances_std,
    }).sort_values(by="permutation_importance_mean", ascending=False).reset_index(drop=True)

    return df_importance, df_perm

def plot_feature_importance(df_importance: pd.DataFrame, output_path: Path):
    """Generates a professional bar chart of top feature importances."""
    fig, ax = plt.subplots(figsize=(10, 6))

    top_n = min(12, len(df_importance))
    plot_df = df_importance.head(top_n).sort_values(by="importance", ascending=True)

    # Friendly labels
    label_map = {
        "pm2_5_ugm3": "PM2.5 Concentration (ug/m3)",
        "pm10_ugm3": "PM10 Concentration (ug/m3)",
        "combustion_pollutant_sum": "Combustion Multi-Pollutant Index",
        "ventilation_index": "Ventilation & Dispersion Index",
        "relative_humidity_pct": "Relative Humidity (%)",
        "temp_humidity_index": "Temperature-Humidity Index (Stagnation)",
        "temperature_c": "Ambient Temperature (°C)",
        "wind_speed_mps": "Wind Speed (m/s)",
        "rain_scavenging_factor": "Rain Scavenging Factor",
        "no2_ugm3": "NO2 Concentration (ug/m3)",
        "co_mgm3": "CO Concentration (mg/m3)",
        "station_density_per_sqkm": "Station Density per sqkm",
        "pm_ratio": "PM2.5 / PM10 Ratio",
        "o3_ugm3": "Ozone (O3) Concentration",
        "monitoring_density_category_Low": "Density Tier: Low",
        "monitoring_density_category_Medium": "Density Tier: Medium"
    }

    clean_labels = [label_map.get(f, f) for f in plot_df["feature"]]

    bars = ax.barh(clean_labels, plot_df["importance"], color="#00695c", alpha=0.85, height=0.65)
    ax.set_xlabel("Relative Importance Score", fontsize=11, fontweight="bold")
    ax.set_title("Global Feature Importance (Gradient Boosting Regressor)", fontsize=12, fontweight="bold", pad=12)
    ax.bar_label(bars, fmt="%.3f", padding=4, fontsize=9)

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[✓] Feature importance plot saved to: {output_path}")

def generate_local_explanation(input_dict: Dict[str, Any], predicted_aqi: float, top_k: int = 4) -> List[Dict[str, Any]]:
    """
    Produces transparent, plain-language attribution statements for a single localized prediction.
    """
    explanations = []

    # PM2.5 Influence
    pm25 = float(input_dict.get("pm2_5_ugm3", 0.0))
    if pm25 > 90.0:
        explanations.append({
            "feature": "PM2.5 Concentration",
            "value": f"{pm25:.1f} ug/m3",
            "impact": "Major Positive Driver (Increases AQI)",
            "explanation": f"Elevated PM2.5 ({pm25:.1f} ug/m3) is the primary driver pushing the AQI into unhealthy territory."
        })
    elif pm25 > 45.0:
        explanations.append({
            "feature": "PM2.5 Concentration",
            "value": f"{pm25:.1f} ug/m3",
            "impact": "Moderate Contributor",
            "explanation": f"Moderate PM2.5 levels ({pm25:.1f} ug/m3) consistently contribute to baseline atmospheric particulate loading."
        })
    else:
        explanations.append({
            "feature": "PM2.5 Concentration",
            "value": f"{pm25:.1f} ug/m3",
            "impact": "Low / Clean Baseline",
            "explanation": f"Low PM2.5 concentration ({pm25:.1f} ug/m3) prevents rapid escalation of the index."
        })

    # Ventilation & Wind
    wind = float(input_dict.get("wind_speed_mps", 0.0))
    temp = float(input_dict.get("temperature_c", 0.0))
    if wind < 1.8:
        explanations.append({
            "feature": "Low Wind Speed (Stagnation)",
            "value": f"{wind:.1f} m/s",
            "impact": "Harmful Stagnation",
            "explanation": f"Sub-critical wind speed ({wind:.1f} m/s) suppresses planetary boundary layer ventilation, trapping local emissions."
        })
    elif wind > 4.5:
        explanations.append({
            "feature": "Breezy Wind Dispersion",
            "value": f"{wind:.1f} m/s",
            "impact": "Beneficial Dilution",
            "explanation": f"Active wind speed ({wind:.1f} m/s) accelerates atmospheric mixing, helping dilute particulate concentrations."
        })

    # Precipitation
    rain = float(input_dict.get("rainfall_mm", 0.0))
    if rain > 3.0:
        explanations.append({
            "feature": "Precipitation Scavenging",
            "value": f"{rain:.1f} mm",
            "impact": "Beneficial Scavenging",
            "explanation": f"Rainfall accumulation ({rain:.1f} mm) drives wet deposition, cleansing suspended aerosols from the air column."
        })

    # Humidity
    rh = float(input_dict.get("relative_humidity_pct", 0.0))
    if rh > 75.0 and temp < 20.0:
        explanations.append({
            "feature": "High Humidity & Cold Air",
            "value": f"{rh:.1f}% RH, {temp:.1f}°C",
            "impact": "Inversion Risk",
            "explanation": f"High relative humidity coupled with cold ambient air favors hygroscopic aerosol growth and thermal inversion trapping."
        })

    # Monitoring Coverage
    density_cat = input_dict.get("monitoring_density_category", "Medium")
    if density_cat == "Low":
        explanations.append({
            "feature": "Sparse Monitoring Density",
            "value": "Low Density Tier",
            "impact": "Elevated Exposure Uncertainty",
            "explanation": "Limited sensor telemetry in this locality introduces higher microclimate variance and wider confidence intervals."
        })

    return explanations[:top_k]

def run_explainability_pipeline():
    """Calculates and exports global explainability artifacts."""
    print("[*] Running Explainable AI pipeline...")
    df_imp, df_perm = compute_global_feature_importance()
    plot_feature_importance(df_imp, FIGURES_DIR / "feature_importance.png")
    print("[✓] Top 5 Global Influential Features:")
    for idx, row in df_imp.head(5).iterrows():
        print(f"    {idx+1}. {row['feature']}: {row['importance']:.4f}")

if __name__ == "__main__":
    run_explainability_pipeline()
