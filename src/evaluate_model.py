"""
Model Evaluation and Diagnostics Module
Generates regression performance charts, actual vs predicted analysis,
and residual error distribution figures.
"""

import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import (
    MODEL_METRICS_PATH,
    FIGURES_DIR,
    PROCESSED_DATA_PATH,
    MODEL_METADATA_PATH,
)

# Apply clean academic plotting aesthetics
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8

def plot_model_comparison(metrics_path: Path, output_path: Path):
    """Generates comparative bar chart of MAE, RMSE, and R2 across tested algorithms."""
    with open(metrics_path, "r") as f:
        metrics = json.load(f)

    models = list(metrics.keys())
    mae_vals = [metrics[m]["test"]["MAE"] for m in models]
    rmse_vals = [metrics[m]["test"]["RMSE"] for m in models]
    r2_vals = [metrics[m]["test"]["R2"] for m in models]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))

    colors = ["#2b5c8f", "#2e7d32", "#d84315"]

    # MAE Plot
    bars0 = axes[0].bar(models, mae_vals, color=colors, alpha=0.85, width=0.55)
    axes[0].set_title("Test Mean Absolute Error (MAE)", fontsize=12, fontweight="bold", pad=10)
    axes[0].set_ylabel("Error (AQI Units)")
    axes[0].bar_label(bars0, fmt="%.2f", padding=3, fontweight="bold")
    axes[0].tick_params(axis="x", rotation=15)

    # RMSE Plot
    bars1 = axes[1].bar(models, rmse_vals, color=colors, alpha=0.85, width=0.55)
    axes[1].set_title("Test Root Mean Squared Error (RMSE)", fontsize=12, fontweight="bold", pad=10)
    axes[1].set_ylabel("Error (AQI Units)")
    axes[1].bar_label(bars1, fmt="%.2f", padding=3, fontweight="bold")
    axes[1].tick_params(axis="x", rotation=15)

    # R2 Plot
    bars2 = axes[2].bar(models, r2_vals, color=colors, alpha=0.85, width=0.55)
    axes[2].set_title("Test Explained Variance ($R^2$ Score)", fontsize=12, fontweight="bold", pad=10)
    axes[2].set_ylabel("$R^2$ Coefficient")
    axes[2].set_ylim(0, 1.05)
    axes[2].bar_label(bars2, fmt="%.3f", padding=3, fontweight="bold")
    axes[2].tick_params(axis="x", rotation=15)

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[✓] Model comparison plot saved to: {output_path}")

def plot_actual_vs_predicted(test_df_path: Path, output_path: Path):
    """Generates actual vs predicted scatter plot with 45-degree identity line."""
    df = pd.read_csv(test_df_path)
    y_true = df["aqi"]
    y_pred = df["predicted_aqi"]

    fig, ax = plt.subplots(figsize=(7, 6))

    # Scatter with density hue
    scatter = ax.scatter(y_true, y_pred, alpha=0.6, edgecolors="none", c="#1976d2", s=28, label="Test Observations")
    
    # 45-degree reference line
    min_val = min(y_true.min(), y_pred.min()) - 10
    max_val = max(y_true.max(), y_pred.max()) + 10
    ax.plot([min_val, max_val], [min_val, max_val], color="#d32f2f", linestyle="--", linewidth=1.8, label="Ideal Prediction (1:1)")

    ax.set_xlim(min_val, max_val)
    ax.set_ylim(min_val, max_val)
    ax.set_xlabel("Actual Ground Truth AQI", fontsize=11, fontweight="bold")
    ax.set_ylabel("Model Predicted AQI", fontsize=11, fontweight="bold")
    ax.set_title("Actual vs. Predicted AQI on Held-Out Test Set", fontsize=12, fontweight="bold", pad=12)
    ax.legend(frameon=True, loc="upper left")

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[✓] Actual vs predicted plot saved to: {output_path}")

def plot_residual_diagnostics(test_df_path: Path, output_path: Path):
    """Generates residual vs predicted and residual distribution plots."""
    df = pd.read_csv(test_df_path)
    residuals = df["residual"]
    y_pred = df["predicted_aqi"]

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

    # Subplot 1: Residuals vs Predicted
    axes[0].scatter(y_pred, residuals, alpha=0.55, color="#00796b", edgecolors="none", s=25)
    axes[0].axhline(0, color="#d32f2f", linestyle="--", linewidth=1.5)
    axes[0].set_xlabel("Predicted AQI", fontsize=11, fontweight="bold")
    axes[0].set_ylabel("Residual (Actual - Predicted)", fontsize=11, fontweight="bold")
    axes[0].set_title("Residuals vs. Fitted Values (Homoscedasticity)", fontsize=12, fontweight="bold")

    # Subplot 2: Histogram & KDE of Residuals
    sns.histplot(residuals, kde=True, ax=axes[1], color="#3949ab", bins=30, alpha=0.6)
    axes[1].axvline(0, color="#d32f2f", linestyle="--", linewidth=1.5, label="Zero Error Line")
    axes[1].axvline(residuals.mean(), color="#f57c00", linestyle="-", linewidth=1.5, label=f"Mean Error: {residuals.mean():.2f}")
    axes[1].set_xlabel("Residual (Actual - Predicted)", fontsize=11, fontweight="bold")
    axes[1].set_ylabel("Density / Count", fontsize=11, fontweight="bold")
    axes[1].set_title("Residual Error Distribution", fontsize=12, fontweight="bold")
    axes[1].legend(frameon=True)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[✓] Residual diagnostics plot saved to: {output_path}")

def run_evaluation_suite():
    """Coordinates generation of all evaluation figures and summaries."""
    print("[*] Generating comprehensive model evaluation diagnostics...")
    test_eval_path = PROCESSED_DATA_PATH.parent / "test_evaluation_data.csv"
    if not test_eval_path.exists():
        raise FileNotFoundError(f"Test evaluation data not found at {test_eval_path}. Run train_model.py first.")

    plot_model_comparison(MODEL_METRICS_PATH, FIGURES_DIR / "model_comparison.png")
    plot_actual_vs_predicted(test_eval_path, FIGURES_DIR / "actual_vs_predicted.png")
    plot_residual_diagnostics(test_eval_path, FIGURES_DIR / "residual_plot.png")
    print("[✓] All model evaluation figures successfully generated.")

if __name__ == "__main__":
    run_evaluation_suite()
