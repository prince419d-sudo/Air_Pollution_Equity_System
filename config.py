"""
Configuration Module for Weather-Aware Air-Pollution Exposure Equity Analysis System
Project ID: SIH26082 | Course: AI Foundations
"""

import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_PATH = DATA_DIR / "raw" / "environmental_data.csv"
PROCESSED_DATA_PATH = DATA_DIR / "processed" / "cleaned_data.csv"
DATA_README_PATH = DATA_DIR / "README.md"

MODELS_DIR = BASE_DIR / "models"
BEST_MODEL_PATH = MODELS_DIR / "best_model.pkl"
PREPROCESSOR_PATH = MODELS_DIR / "preprocessor.pkl"
MODEL_METADATA_PATH = MODELS_DIR / "model_metadata.json"

REPORTS_DIR = BASE_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
MODEL_METRICS_PATH = REPORTS_DIR / "model_metrics.json"
FAIRNESS_METRICS_PATH = REPORTS_DIR / "fairness_metrics.json"

DOCUMENTATION_DIR = BASE_DIR / "documentation"
PRESENTATION_DIR = BASE_DIR / "presentation"

# Ensure all directories exist
for directory in [DATA_DIR / "raw", DATA_DIR / "processed", MODELS_DIR, REPORTS_DIR, FIGURES_DIR, DOCUMENTATION_DIR, PRESENTATION_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Random Seed for Complete Reproducibility
RANDOM_SEED = 42

# Column Definitions
ID_COLS = ["record_id", "locality_id", "locality_name", "timestamp", "latitude", "longitude"]

RAW_NUMERICAL_FEATURES = [
    "temperature_c",
    "relative_humidity_pct",
    "wind_speed_mps",
    "wind_direction_deg",
    "rainfall_mm",
    "pm2_5_ugm3",
    "pm10_ugm3",
    "no2_ugm3",
    "so2_ugm3",
    "co_mgm3",
    "o3_ugm3",
    "station_density_per_sqkm",
]

CATEGORICAL_FEATURES = ["monitoring_density_category"]

TARGET_FEATURE = "aqi"

DERIVED_FEATURES = [
    "ventilation_index",
    "temp_humidity_index",
    "rain_scavenging_factor",
    "pm_ratio",
    "combustion_pollutant_sum",
]

FEATURE_COLUMNS = RAW_NUMERICAL_FEATURES + DERIVED_FEATURES

# Monitoring Density Group Definitions
MONITORING_DENSITY_THRESHOLDS = {
    "Low": (0.0, 1.2),
    "Medium": (1.2, 3.0),
    "High": (3.0, 10.0),
}

# CPCB / National AQI Standard Categorization
AQI_CATEGORIES = [
    {"min": 0, "max": 50, "label": "Good", "color": "#009966", "advisory": "Minimal impact. Clean air quality."},
    {"min": 51, "max": 100, "label": "Satisfactory", "color": "#79bc6a", "advisory": "Minor breathing discomfort to sensitive people."},
    {"min": 101, "max": 200, "label": "Moderate", "color": "#bbcf4c", "advisory": "Breathing discomfort to the people with lung, asthma and heart diseases."},
    {"min": 201, "max": 300, "label": "Poor", "color": "#eec20b", "advisory": "Breathing discomfort to most people on prolonged exposure."},
    {"min": 301, "max": 400, "label": "Very Poor", "color": "#f29c33", "advisory": "Respiratory illness on prolonged exposure."},
    {"min": 401, "max": 500, "label": "Severe", "color": "#e93f33", "advisory": "Affects healthy people and seriously impacts those with existing diseases."},
]

def get_aqi_category(aqi_val: float) -> dict:
    """Returns the descriptive category dict for a given numerical AQI value."""
    clamped = max(0.0, min(500.0, float(aqi_val)))
    for cat in AQI_CATEGORIES:
        if cat["min"] <= clamped <= cat["max"]:
            return cat
    return AQI_CATEGORIES[-1]
