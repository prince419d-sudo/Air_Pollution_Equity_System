"""
Unified Localized AQI Prediction and Decision Support Service
Orchestrates preprocessing, model regression, calibrated uncertainty bounds,
multi-factor confidence scoring, and local explainability.
"""

import json
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import (
    BEST_MODEL_PATH,
    PREPROCESSOR_PATH,
    MODEL_METADATA_PATH,
    FEATURE_COLUMNS,
    CATEGORICAL_FEATURES,
    get_aqi_category,
)
from src.feature_engineering import compute_derived_features
from src.uncertainty import UncertaintyEstimator
from src.explainability import generate_local_explanation

class AQIPredictionService:
    """
    Production-grade inference service for localized AQI prediction.
    """
    def __init__(self):
        self.model = None
        self.preprocessor = None
        self.metadata = {}
        self.uncertainty_estimator = None
        self._load_artifacts()

    def _load_artifacts(self):
        """Loads serialized pipeline, trained model, and metadata."""
        if not BEST_MODEL_PATH.exists() or not PREPROCESSOR_PATH.exists():
            raise FileNotFoundError("Trained model artifacts not found. Please run train_model.py first.")

        self.model = joblib.load(BEST_MODEL_PATH)
        self.preprocessor = joblib.load(PREPROCESSOR_PATH)

        if MODEL_METADATA_PATH.exists():
            with open(MODEL_METADATA_PATH, "r") as f:
                self.metadata = json.load(f)

        self.uncertainty_estimator = UncertaintyEstimator()

    def predict_aqi(self, input_data: Dict[str, Any], confidence_level: float = 0.95) -> Dict[str, Any]:
        """
        Executes end-to-end localized AQI prediction with uncertainty & explainability.
        
        Args:
            input_data: dictionary containing weather and pollutant measurements
            confidence_level: 0.90 or 0.95
        
        Returns:
            Comprehensive result dictionary with prediction, interval, confidence, and explanations.
        """
        # Convert dictionary to single-row DataFrame
        df_input = pd.DataFrame([input_data])

        # Step 1: Compute derived domain features
        df_features = compute_derived_features(df_input)

        # Step 2: Transform features through fitted preprocessor
        all_features = FEATURE_COLUMNS + CATEGORICAL_FEATURES
        X_trans = self.preprocessor.transform(df_features[all_features])

        # Step 3: Model Prediction
        raw_pred = float(self.model.predict(X_trans)[0])
        predicted_aqi = round(max(0.0, min(500.0, raw_pred)), 1)

        # Step 4: AQI Category & Advisory
        category_info = get_aqi_category(predicted_aqi)

        # Step 5: Calibrated Prediction Intervals
        density_tier = input_data.get("monitoring_density_category", "Medium")
        lower_bound, upper_bound, half_width = self.uncertainty_estimator.compute_prediction_interval(
            predicted_aqi, monitoring_tier=density_tier, confidence_level=confidence_level
        )

        # Step 6: Multi-Factor Data Confidence Indicator
        confidence_info = self.uncertainty_estimator.calculate_data_confidence_indicator(
            input_data, monitoring_tier=density_tier, interval_half_width=half_width
        )

        # Step 7: Local Plain-Language Explainability
        explanations = generate_local_explanation(input_data, predicted_aqi, top_k=4)

        # Step 8: Actionable Decision Support Recommendations
        actionable_guidance = []
        if predicted_aqi > 300:
            actionable_guidance.append("Critical: Restrict outdoor physical activity and enforce industrial dust controls.")
            actionable_guidance.append("Hospitals should prepare emergency respiratory treatment resources.")
        elif predicted_aqi > 200:
            actionable_guidance.append("Vulnerable groups (children, elderly, asthmatics) must avoid prolonged outdoor exertion.")
            actionable_guidance.append("Activate urban mechanical street sweeping and water mist sprinklers.")
        elif predicted_aqi > 100:
            actionable_guidance.append("Sensitive individuals should limit prolonged outdoor exertion.")
        else:
            actionable_guidance.append("Air quality is currently acceptable. Normal outdoor activities permissible.")

        if density_tier == "Low":
            actionable_guidance.append(
                "Sensor Warning: This locality has sparse monitoring coverage. "
                "Deploy temporary mobile air quality sensors to confirm local hotspot spikes."
            )

        return {
            "locality_name": input_data.get("locality_name", "Selected Locality"),
            "monitoring_density_category": density_tier,
            "station_density_per_sqkm": input_data.get("station_density_per_sqkm", 1.5),
            "predicted_aqi": predicted_aqi,
            "category": category_info["label"],
            "category_color": category_info["color"],
            "health_advisory": category_info["advisory"],
            "prediction_interval": {
                "confidence_level": f"{int(confidence_level * 100)}%",
                "lower_bound": lower_bound,
                "upper_bound": upper_bound,
                "interval_half_width": half_width,
            },
            "data_confidence": confidence_info,
            "key_factors": explanations,
            "actionable_guidance": actionable_guidance,
            "model_used": self.metadata.get("model_name", "Gradient Boosting Regressor"),
        }

if __name__ == "__main__":
    service = AQIPredictionService()
    sample_input = {
        "locality_name": "LPU Campus (Chaheru, Phagwara)",
        "monitoring_density_category": "Medium",
        "station_density_per_sqkm": 2.8,
        "temperature_c": 22.5,
        "relative_humidity_pct": 82.0,
        "wind_speed_mps": 1.2,
        "wind_direction_deg": 310.0,
        "rainfall_mm": 0.0,
        "pm2_5_ugm3": 135.0,
        "pm10_ugm3": 240.0,
        "no2_ugm3": 45.0,
        "so2_ugm3": 18.0,
        "co_mgm3": 1.5,
        "o3_ugm3": 35.0,
    }
    result = service.predict_aqi(sample_input)
    print("\n--- Unified Prediction Result ---")
    print(f"Predicted AQI: {result['predicted_aqi']} ({result['category']})")
    print(f"95% Prediction Interval: [{result['prediction_interval']['lower_bound']} - {result['prediction_interval']['upper_bound']}] AQI")
    print(f"Confidence Score: {result['data_confidence']['score']}% ({result['data_confidence']['rating']})")
    print("Actionable Guidance:")
    for g in result['actionable_guidance']:
        print(f"  - {g}")
