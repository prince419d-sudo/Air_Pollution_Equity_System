"""
Unit Tests for Fairness and Environmental Justice Auditing.
"""

import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.fairness_analysis import compute_group_fairness_metrics

@pytest.fixture
def mock_evaluation_dataset():
    """Generates synthetic test evaluation dataset with known group disparities."""
    records = []
    # High density: low error (MAE ~ 2.0)
    for _ in range(50):
        actual = np.random.uniform(100, 300)
        pred = actual + np.random.normal(0, 2.0)
        records.append({
            "monitoring_density_category": "High",
            "aqi": actual,
            "predicted_aqi": pred,
        })

    # Medium density: moderate error (MAE ~ 4.0)
    for _ in range(50):
        actual = np.random.uniform(100, 300)
        pred = actual + np.random.normal(0, 4.0)
        records.append({
            "monitoring_density_category": "Medium",
            "aqi": actual,
            "predicted_aqi": pred,
        })

    # Low density: elevated error (MAE ~ 7.0)
    for _ in range(50):
        actual = np.random.uniform(100, 300)
        pred = actual + np.random.normal(0, 7.0)
        records.append({
            "monitoring_density_category": "Low",
            "aqi": actual,
            "predicted_aqi": pred,
        })

    return pd.DataFrame(records)

def test_fairness_gap_computation(mock_evaluation_dataset):
    """Verifies calculation of group metrics and empirical Fairness Gap."""
    results = compute_group_fairness_metrics(mock_evaluation_dataset)

    assert "groups" in results
    assert "High" in results["groups"]
    assert "Medium" in results["groups"]
    assert "Low" in results["groups"]

    high_mae = results["groups"]["High"]["MAE"]
    low_mae = results["groups"]["Low"]["MAE"]
    gap = results["fairness_gap"]

    # Assert Fairness Gap formula: MAE(Low) - MAE(High)
    assert round(gap, 4) == round(low_mae - high_mae, 4), "Fairness gap formula mismatch."
    assert gap > 0, "Expected positive fairness gap given higher noise in low density group."

    # Sample sizes check
    assert results["groups"]["High"]["sample_size"] == 50
    assert results["groups"]["Low"]["sample_size"] == 50

def test_fairness_interpretation_generation(mock_evaluation_dataset):
    """Verifies that plain-language interpretation is generated and actionable."""
    results = compute_group_fairness_metrics(mock_evaluation_dataset)
    assert "interpretation" in results
    assert isinstance(results["interpretation"], str)
    assert "Low-Monitoring" in results["interpretation"]
    assert "Objective 2" in results["interpretation"]
