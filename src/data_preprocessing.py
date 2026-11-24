"""
Data Preprocessing Module
Handles data loading, validation, missing value imputation, outlier management,
and data cleanliness checks without data leakage.
"""

import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import RAW_DATA_PATH, PROCESSED_DATA_PATH, RAW_NUMERICAL_FEATURES, TARGET_FEATURE

class DataPreprocessor:
    """
    Validates, cleans, and prepares raw environmental telemetry data.
    """
    def __init__(self):
        self.validation_summary: Dict[str, Any] = {}

    def validate_data(self, df: pd.DataFrame) -> Tuple[bool, Dict[str, Any]]:
        """
        Executes strict data validation rules on raw environmental telemetry.
        """
        report = {
            "initial_rows": len(df),
            "initial_cols": len(df.columns),
            "missing_values": df.isnull().sum().to_dict(),
            "duplicates": int(df.duplicated(subset=["record_id"]).sum()),
            "out_of_range": {}
        }

        # Check physical domain limits
        limits = {
            "temperature_c": (-10.0, 55.0),
            "relative_humidity_pct": (0.0, 100.0),
            "wind_speed_mps": (0.0, 50.0),
            "rainfall_mm": (0.0, 500.0),
            "pm2_5_ugm3": (0.0, 1000.0),
            "pm10_ugm3": (0.0, 1500.0),
            "no2_ugm3": (0.0, 500.0),
            "so2_ugm3": (0.0, 500.0),
            "co_mgm3": (0.0, 50.0),
            "o3_ugm3": (0.0, 500.0),
            "station_density_per_sqkm": (0.0, 20.0),
            "aqi": (0.0, 500.0)
        }

        for col, (low, high) in limits.items():
            if col in df.columns:
                violations = int(((df[col] < low) | (df[col] > high)).sum())
                if violations > 0:
                    report["out_of_range"][col] = violations

        self.validation_summary = report
        is_valid = (report["duplicates"] == 0) and (len(report["out_of_range"]) == 0)
        return is_valid, report

    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Performs robust data cleaning:
          - Drops exact and record_id duplicates
          - Imputes missing numerical values with median
          - Clamps values to physically permissible boundaries
          - Enforces appropriate datatypes
        """
        df_clean = df.copy()

        # 1. Remove duplicate observations
        df_clean = df_clean.drop_duplicates(subset=["record_id"]).reset_index(drop=True)

        # 2. Datetime type conversion
        if "timestamp" in df_clean.columns:
            df_clean["timestamp"] = pd.to_datetime(df_clean["timestamp"], errors="coerce")

        # 3. Numeric conversions and missing value imputation
        for col in RAW_NUMERICAL_FEATURES:
            if col in df_clean.columns:
                df_clean[col] = pd.to_numeric(df_clean[col], errors="coerce")
                if df_clean[col].isnull().any():
                    median_val = df_clean[col].median()
                    df_clean[col] = df_clean[col].fillna(median_val)

        if TARGET_FEATURE in df_clean.columns:
            df_clean[TARGET_FEATURE] = pd.to_numeric(df_clean[TARGET_FEATURE], errors="coerce")
            if df_clean[TARGET_FEATURE].isnull().any():
                df_clean = df_clean.dropna(subset=[TARGET_FEATURE])

        # 4. Outlier containment (physical domain clamping)
        clamping_rules = {
            "temperature_c": (-5.0, 52.0),
            "relative_humidity_pct": (5.0, 100.0),
            "wind_speed_mps": (0.1, 30.0),
            "rainfall_mm": (0.0, 300.0),
            "pm2_5_ugm3": (1.0, 800.0),
            "pm10_ugm3": (2.0, 1200.0),
            "no2_ugm3": (0.5, 400.0),
            "so2_ugm3": (0.5, 400.0),
            "co_mgm3": (0.05, 30.0),
            "o3_ugm3": (1.0, 400.0),
            "aqi": (0.0, 500.0)
        }

        for col, (min_v, max_v) in clamping_rules.items():
            if col in df_clean.columns:
                df_clean[col] = df_clean[col].clip(lower=min_v, upper=max_v)

        return df_clean

def load_and_preprocess_raw_data() -> pd.DataFrame:
    """Convenience function to load raw data and return cleaned DataFrame."""
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(f"Raw environmental data not found at {RAW_DATA_PATH}. Please run generate_data.py first.")
    raw_df = pd.read_csv(RAW_DATA_PATH)
    preprocessor = DataPreprocessor()
    is_valid, report = preprocessor.validate_data(raw_df)
    print(f"[*] Raw Data Validation Passed: {is_valid}")
    cleaned_df = preprocessor.clean_data(raw_df)
    print(f"[✓] Data cleaned successfully. Remaining records: {len(cleaned_df)}")
    return cleaned_df

if __name__ == "__main__":
    df = load_and_preprocess_raw_data()
