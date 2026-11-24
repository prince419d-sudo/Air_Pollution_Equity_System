"""
Feature Engineering Module
Constructs atmospheric dispersion, wet scavenging, stagnation,
and multi-pollutant interaction indicators for enhanced AQI regression.
"""

import numpy as np
import pandas as pd
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import RAW_NUMERICAL_FEATURES, DERIVED_FEATURES, PROCESSED_DATA_PATH
from src.data_preprocessing import load_and_preprocess_raw_data

def compute_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes domain-specific atmospheric and multi-pollutant features:
    
    1. ventilation_index: Wind speed * (1 + Temp/50)
       - Proxy for planetary boundary layer ventilation and dispersion capability.
    
    2. temp_humidity_index: (Humidity / 100) * max(0, 35 - Wind Speed)
       - Characterizes stagnant, humid conditions that accelerate secondary aerosol formation.
    
    3. rain_scavenging_factor: exp(-Rainfall / 8.0)
       - Models exponential washout and wet deposition of particulates.
    
    4. pm_ratio: PM2.5 / (PM10 + epsilon)
       - Proportion of fine particulate matter, indicating combustion vs mechanical dust.
    
    5. combustion_pollutant_sum: (NO2/80) + (SO2/80) + (CO/2.0)
       - Composite normalized index reflecting industrial and vehicular combustion loads.
    """
    df_feat = df.copy()

    # 1. Atmospheric Ventilation / Dispersion Index
    # Higher ventilation index accelerates pollutant dilution
    df_feat["ventilation_index"] = df_feat["wind_speed_mps"] * (1.0 + df_feat["temperature_c"] / 50.0)

    # 2. Temperature-Humidity Stagnation Indicator
    df_feat["temp_humidity_index"] = (df_feat["relative_humidity_pct"] / 100.0) * np.maximum(
        0.0, 35.0 - df_feat["wind_speed_mps"]
    )

    # 3. Wet Scavenging Factor (wash-out effect, ranges from 0.0 to 1.0)
    df_feat["rain_scavenging_factor"] = np.exp(-df_feat["rainfall_mm"] / 8.0)

    # 4. Particulate Ratio PM2.5 to PM10
    df_feat["pm_ratio"] = df_feat["pm2_5_ugm3"] / (df_feat["pm10_ugm3"] + 1e-5)
    df_feat["pm_ratio"] = df_feat["pm_ratio"].clip(0.05, 1.0)

    # 5. Composite Combustion Pollutant Load
    df_feat["combustion_pollutant_sum"] = (
        (df_feat["no2_ugm3"] / 80.0) + (df_feat["so2_ugm3"] / 80.0) + (df_feat["co_mgm3"] / 2.0)
    )

    return df_feat

def run_feature_engineering_pipeline() -> pd.DataFrame:
    """
    Executes the full preprocessing and feature engineering sequence,
    saving the clean processed dataset.
    """
    print("[*] Starting end-to-end preprocessing & feature engineering pipeline...")
    cleaned_df = load_and_preprocess_raw_data()
    processed_df = compute_derived_features(cleaned_df)

    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    processed_df.to_csv(PROCESSED_DATA_PATH, index=False)
    print(f"[✓] Successfully generated processed dataset with {processed_df.shape[1]} columns.")
    print(f"[✓] Saved processed data to: {PROCESSED_DATA_PATH}")
    return processed_df

if __name__ == "__main__":
    run_feature_engineering_pipeline()
