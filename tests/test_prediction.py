"""
Unit and Integration Tests for Localized AQI Prediction and Uncertainty Pipeline.
"""

import pytest
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.prediction import AQIPredictionService
from config import BEST_MODEL_PATH, PREPROCESSOR_PATH

@pytest.fixture(scope="module")
def prediction_service():
    """Initializes the unified inference pipeline."""
    return AQIPredictionService()

def test_artifacts_exist():
    """Ensures model and preprocessor artifacts exist on disk."""
    assert BEST_MODEL_PATH.exists(), f"Model file {BEST_MODEL_PATH} not found."
    assert PREPROCESSOR_PATH.exists(), f"Preprocessor file {PREPROCESSOR_PATH} not found."

def test_prediction_output_structure(prediction_service):
    """Verifies that the prediction payload returns all expected fields."""
    sample_payload = {
        "locality_name": "Test Locality Alpha",
        "monitoring_density_category": "High",
        "station_density_per_sqkm": 4.5,
        "temperature_c": 26.0,
        "relative_humidity_pct": 55.0,
        "wind_speed_mps": 3.0,
        "wind_direction_deg": 315.0,
        "rainfall_mm": 0.0,
        "pm2_5_ugm3": 75.0,
        "pm10_ugm3": 145.0,
        "no2_ugm3": 35.0,
        "so2_ugm3": 15.0,
        "co_mgm3": 1.1,
        "o3_ugm3": 40.0,
    }

    result = prediction_service.predict_aqi(sample_payload, confidence_level=0.95)

    assert "predicted_aqi" in result, "Missing predicted_aqi in response."
    assert isinstance(result["predicted_aqi"], float)
    assert 0.0 <= result["predicted_aqi"] <= 500.0, "Predicted AQI out of valid bounds (0-500)."

    assert "prediction_interval" in result, "Missing prediction_interval in response."
    p_int = result["prediction_interval"]
    assert p_int["lower_bound"] <= result["predicted_aqi"] <= p_int["upper_bound"], (
        "Predicted AQI must lie within its prediction interval bounds."
    )

    assert "data_confidence" in result, "Missing data_confidence in response."
    conf = result["data_confidence"]
    assert 0.0 <= conf["score"] <= 100.0, "Confidence score must be between 0 and 100."
    assert conf["rating"] in ["High Confidence", "Moderate Confidence", "Caution / Sparse Coverage"]

    assert len(result["key_factors"]) > 0, "Explanations list should not be empty."
    assert len(result["actionable_guidance"]) > 0, "Actionable guidance should not be empty."

def test_sparse_monitoring_penalty(prediction_service):
    """Verifies that sparse monitoring yields lower confidence and wider interval."""
    high_density_input = {
        "locality_name": "High Density Zone",
        "monitoring_density_category": "High",
        "station_density_per_sqkm": 5.0,
        "temperature_c": 25.0,
        "relative_humidity_pct": 60.0,
        "wind_speed_mps": 2.5,
        "wind_direction_deg": 300.0,
        "rainfall_mm": 0.0,
        "pm2_5_ugm3": 80.0,
        "pm10_ugm3": 150.0,
        "no2_ugm3": 35.0,
        "so2_ugm3": 15.0,
        "co_mgm3": 1.0,
        "o3_ugm3": 35.0,
    }

    low_density_input = high_density_input.copy()
    low_density_input["locality_name"] = "Low Density Zone"
    low_density_input["monitoring_density_category"] = "Low"
    low_density_input["station_density_per_sqkm"] = 0.5

    res_high = prediction_service.predict_aqi(high_density_input)
    res_low = prediction_service.predict_aqi(low_density_input)

    # Low monitoring density must receive lower confidence score due to coverage deficit
    assert res_low["data_confidence"]["score"] < res_high["data_confidence"]["score"], (
        "Low-density monitoring must be assigned lower confidence score."
    )

    # Low monitoring density interval must be equal to or wider than high density
    width_high = res_high["prediction_interval"]["interval_half_width"]
    width_low = res_low["prediction_interval"]["interval_half_width"]
    assert width_low >= width_high, "Prediction interval in sparse monitoring area must reflect higher variance."
