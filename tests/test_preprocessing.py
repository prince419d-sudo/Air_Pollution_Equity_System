"""
Unit Tests for Data Preprocessing and Feature Engineering Pipelines.
"""

import pytest
import numpy as np
import pandas as pd
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.data_preprocessing import DataPreprocessor
from src.feature_engineering import compute_derived_features

@pytest.fixture
def sample_raw_dataframe():
    """Generates a synthetic dirty DataFrame for testing."""
    data = {
        "record_id": ["REC-001", "REC-002", "REC-002", "REC-003"],  # REC-002 is duplicate
        "locality_id": ["LOC-01", "LOC-01", "LOC-01", "LOC-02"],
        "locality_name": ["Jalandhar Civil Lines", "Jalandhar Civil Lines", "Jalandhar Civil Lines", "LPU Campus"],
        "timestamp": ["2026-01-01 00:00:00", "2026-01-01 03:00:00", "2026-01-01 03:00:00", "2026-01-01 06:00:00"],
        "temperature_c": [25.0, 999.0, 999.0, np.nan],  # Outlier and NaN
        "relative_humidity_pct": [60.0, -15.0, -15.0, 85.0],  # Outlier below 0
        "wind_speed_mps": [3.0, 2.0, 2.0, 1.5],
        "wind_direction_deg": [300.0, 310.0, 310.0, 290.0],
        "rainfall_mm": [0.0, 0.0, 0.0, 10.0],
        "pm2_5_ugm3": [65.0, 120.0, 120.0, 180.0],
        "pm10_ugm3": [130.0, 240.0, 240.0, 320.0],
        "no2_ugm3": [30.0, 50.0, 50.0, 60.0],
        "so2_ugm3": [12.0, 20.0, 20.0, 25.0],
        "co_mgm3": [1.0, 1.5, 1.5, 2.0],
        "o3_ugm3": [35.0, 40.0, 40.0, 30.0],
        "station_density_per_sqkm": [5.4, 5.4, 5.4, 0.7],
        "monitoring_density_category": ["High", "High", "High", "Low"],
        "aqi": [140.0, 220.0, 220.0, 310.0],
    }
    return pd.DataFrame(data)

def test_missing_and_duplicate_handling(sample_raw_dataframe):
    """Verifies that duplicates are dropped and missing values are imputed."""
    preprocessor = DataPreprocessor()
    clean_df = preprocessor.clean_data(sample_raw_dataframe)

    # Assert duplicates removed
    assert len(clean_df) == 3, "Duplicate record_id was not dropped."
    assert clean_df["record_id"].is_unique, "Record IDs must be unique."

    # Assert NaN imputed
    assert clean_df["temperature_c"].isnull().sum() == 0, "Missing temperature was not imputed."

def test_outlier_clamping(sample_raw_dataframe):
    """Verifies that physical domain constraints are strictly enforced."""
    preprocessor = DataPreprocessor()
    clean_df = preprocessor.clean_data(sample_raw_dataframe)

    # Assert temperature does not exceed 52°C
    assert (clean_df["temperature_c"] <= 52.0).all(), "Temperature outlier was not clamped."

    # Assert humidity does not drop below 5%
    assert (clean_df["relative_humidity_pct"] >= 5.0).all(), "Humidity lower bound was not enforced."

def test_derived_features_computation(sample_raw_dataframe):
    """Verifies computation of atmospheric dispersion and multi-pollutant features."""
    preprocessor = DataPreprocessor()
    clean_df = preprocessor.clean_data(sample_raw_dataframe)
    feat_df = compute_derived_features(clean_df)

    derived_cols = [
        "ventilation_index",
        "temp_humidity_index",
        "rain_scavenging_factor",
        "pm_ratio",
        "combustion_pollutant_sum"
    ]

    for col in derived_cols:
        assert col in feat_df.columns, f"Derived column {col} missing."
        assert not feat_df[col].isnull().any(), f"Derived column {col} contains NaNs."

    # Specific physical checks
    # Rain scavenging factor must be between 0 and 1
    assert (feat_df["rain_scavenging_factor"] >= 0.0).all() and (feat_df["rain_scavenging_factor"] <= 1.0).all()

    # PM ratio PM2.5 / PM10 must be between 0.05 and 1.0
    assert (feat_df["pm_ratio"] >= 0.05).all() and (feat_df["pm_ratio"] <= 1.0).all()
