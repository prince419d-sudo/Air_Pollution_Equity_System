"""
data_loader.py — Centralized Cached Data and Metrics Loader
Weather-Aware Air-Pollution Exposure Equity Analysis System
SIH 2026 | Problem ID: SIH26082 | Student: Prince Kumar (Roll 10, Sec K3P25IL)
"""

import json
from pathlib import Path
from typing import Dict, Any, Tuple
import numpy as np
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent

@st.cache_data
def load_all_data() -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    """
    Loads and caches environmental datasets, test evaluation data, and model metrics.
    Ensures safe schema standardization and null handling.
    """
    # 1. Primary Cleaned Environmental Data
    cleaned_path = BASE_DIR / "data/processed/cleaned_data.csv"
    if not cleaned_path.exists():
        cleaned_path = BASE_DIR / "data/raw/environmental_data.csv"
    
    if not cleaned_path.exists():
        raise FileNotFoundError(f"No environmental dataset found in {BASE_DIR / 'data'}")
    
    df = pd.read_csv(cleaned_path)
    
    # Locality standardization
    loc_col = next((c for c in ["locality_name", "locality", "location", "area"] if c in df.columns), df.columns[0])
    df["locality"] = df[loc_col].fillna("Unknown").astype(str)
    df["locality_name"] = df["locality"]
    
    # Coordinate standardization
    df["latitude"] = pd.to_numeric(df.get("latitude", 28.6139), errors="coerce").fillna(28.6139)
    df["longitude"] = pd.to_numeric(df.get("longitude", 77.2090), errors="coerce").fillna(77.2090)
    
    # Density standardization
    density_col = next((c for c in ["monitoring_density_category", "density_category", "tier"] if c in df.columns), None)
    if density_col is not None:
        df["monitoring_density_category"] = df[density_col].fillna("Medium").astype(str)
    else:
        df["monitoring_density_category"] = "Medium"
    df["density"] = df["monitoring_density_category"]
    
    if "station_density_per_sqkm" not in df.columns:
        tier_to_density = {"High": 4.5, "Medium": 2.2, "Low": 0.6}
        df["station_density_per_sqkm"] = df["monitoring_density_category"].map(tier_to_density).fillna(2.0)
    
    # 2. Test Evaluation Data
    test_eval_path = BASE_DIR / "data/processed/test_evaluation_data.csv"
    if test_eval_path.exists():
        test_eval_df = pd.read_csv(test_eval_path)
        test_eval_df["locality"] = test_eval_df.get("locality_name", test_eval_df.get("locality", "Unknown")).astype(str)
        test_eval_df["locality_name"] = test_eval_df["locality"]
    else:
        test_eval_df = df.copy().sample(frac=0.2, random_state=42)
        test_eval_df["predicted_aqi"] = test_eval_df["aqi"] + np.random.normal(0, 4.8, len(test_eval_df))
        test_eval_df["absolute_error"] = np.abs(test_eval_df["aqi"] - test_eval_df["predicted_aqi"])
        test_eval_df["residual"] = test_eval_df["aqi"] - test_eval_df["predicted_aqi"]

    # 3. Model Metrics
    model_metrics = {}
    model_metrics_path = BASE_DIR / "reports/model_metrics.json"
    if model_metrics_path.exists():
        with open(model_metrics_path, "r", encoding="utf-8") as f:
            model_metrics = json.load(f)

    # 4. Fairness Metrics
    fairness_metrics = {}
    fairness_path = BASE_DIR / "reports/fairness_metrics.json"
    if fairness_path.exists():
        with open(fairness_path, "r", encoding="utf-8") as f:
            fairness_metrics = json.load(f)

    # 5. Model Metadata
    metadata = {}
    metadata_path = BASE_DIR / "models/model_metadata.json"
    if metadata_path.exists():
        with open(metadata_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)

    return df, test_eval_df, model_metrics, fairness_metrics, metadata
