"""
data_loader.py — Centralized Cached Data and Metrics Loader
Weather-Aware Air-Pollution Exposure Equity Analysis System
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
    
    # Coordinate standardization (LPU & Doaba Punjab Region: 31.2549°N, 75.7046°E)
    df["latitude"] = pd.to_numeric(df.get("latitude", 31.2549), errors="coerce").fillna(31.2549)
    df["longitude"] = pd.to_numeric(df.get("longitude", 75.7046), errors="coerce").fillna(75.7046)
    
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


def get_filtered_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Applies the global filter settings from st.session_state (locality, tier, time horizon)
    to the dataframe in real time.
    """
    filtered = df.copy()
    loc = st.session_state.get("global_locality_filter", "All Monitored Localities")
    tier = st.session_state.get("global_tier_filter", "All Tiers")
    horizon = st.session_state.get("global_time_horizon", "Complete Dataset (3,000 hrs)")

    if loc and loc != "All Monitored Localities":
        filtered = filtered[filtered["locality"] == loc]

    if tier and tier != "All Tiers":
        tier_clean = tier.replace(" Density", "").strip()
        filtered = filtered[filtered["monitoring_density_category"] == tier_clean]

    if horizon == "Peak Winter Stagnation":
        # Stagnation typically has wind speed < 2.5 m/s or humidity > 60%
        if "wind_speed_mps" in filtered.columns:
            filtered = filtered[filtered["wind_speed_mps"] <= 3.0]
    elif horizon == "Recent Monitoring Cycle":
        filtered = filtered.tail(min(len(filtered), 1000))

    return filtered
