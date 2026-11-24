"""
Fairness and Environmental Justice Evaluation Module
Audits predictive performance disparities across monitoring station density groups
(High, Medium, Low), calculating the empirical Fairness Gap and group-wise error distributions.
"""

import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any, Tuple
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import (
    PROCESSED_DATA_PATH,
    FAIRNESS_METRICS_PATH,
    FIGURES_DIR,
)

# Clean academic plotting aesthetics
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"

def compute_group_fairness_metrics(test_eval_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Computes regression error metrics stratified by monitoring density tier.
    """
    groups = ["High", "Medium", "Low"]
    group_stats = {}

    for grp in groups:
        subset = test_eval_df[test_eval_df["monitoring_density_category"] == grp]
        n_obs = len(subset)
        if n_obs == 0:
            continue

        y_true = subset["aqi"].values
        y_pred = subset["predicted_aqi"].values
        abs_err = np.abs(y_true - y_pred)
        residuals = y_true - y_pred

        mae = float(np.mean(abs_err))
        rmse = float(np.sqrt(np.mean(residuals ** 2)))
        mean_err = float(np.mean(residuals))  # systematic bias
        median_err = float(np.median(abs_err))
        max_err = float(np.max(abs_err))
        std_err = float(np.std(abs_err))

        group_stats[grp] = {
            "sample_size": int(n_obs),
            "percentage_of_test": round(float(n_obs / len(test_eval_df) * 100), 2),
            "MAE": round(mae, 4),
            "RMSE": round(rmse, 4),
            "Mean_Prediction_Error_Bias": round(mean_err, 4),
            "Median_Absolute_Error": round(median_err, 4),
            "Std_Absolute_Error": round(std_err, 4),
            "Max_Absolute_Error": round(max_err, 4),
        }

    # Calculate Fairness Gap: MAE(Low) - MAE(High)
    mae_low = group_stats["Low"]["MAE"]
    mae_high = group_stats["High"]["MAE"]
    fairness_gap = round(float(mae_low - mae_high), 4)

    # Relative Disparity Percentage
    rel_disparity_pct = round(float(((mae_low - mae_high) / (mae_high + 1e-6)) * 100), 2)

    # Rigorous Academic Interpretation
    if fairness_gap > 1.0:
        interpretation = (
            f"Statistically observable predictive disparity detected. The Low-Monitoring group "
            f"experiences a higher average absolute error of +{fairness_gap:.2f} AQI points "
            f"({rel_disparity_pct}% higher error than High-Monitoring localities). "
            f"This confirms Objective 2 hypothesis: localities with sparser monitoring infrastructure "
            f"suffer from degraded model precision, demonstrating an environmental equity gap."
        )
    elif fairness_gap < -1.0:
        interpretation = (
            f"Unexpected negative fairness gap of {fairness_gap:.2f} AQI points observed, "
            f"indicating lower error in sparsely monitored zones. Verify sample distribution or spatial clustering."
        )
    else:
        interpretation = (
            f"Equitable predictive parity observed across monitoring strata. "
            f"Fairness Gap is negligible ({fairness_gap:.2f} AQI points), showing uniform performance."
        )

    results = {
        "groups": group_stats,
        "fairness_gap": fairness_gap,
        "relative_disparity_percent": rel_disparity_pct,
        "interpretation": interpretation,
        "academic_disclosure": (
            "These empirical measurements evaluate algorithmic accuracy disparities. In real-world deployments, "
            "sparse monitoring exacerbates exposure misclassification in vulnerable communities. "
            "Infrastructure investments should prioritize low-density monitoring zones."
        ),
    }

    return results

def plot_fairness_mae_comparison(fairness_results: Dict[str, Any], output_path: Path):
    """Generates bar chart comparing MAE and RMSE across High, Medium, and Low monitoring groups."""
    groups = ["High", "Medium", "Low"]
    maes = [fairness_results["groups"][g]["MAE"] for g in groups]
    rmses = [fairness_results["groups"][g]["RMSE"] for g in groups]
    samples = [fairness_results["groups"][g]["sample_size"] for g in groups]

    fig, ax = plt.subplots(figsize=(8, 5.5))
    x = np.arange(len(groups))
    width = 0.35

    bars1 = ax.bar(x - width/2, maes, width, label="Mean Absolute Error (MAE)", color="#1b5e20", alpha=0.85)
    bars2 = ax.bar(x + width/2, rmses, width, label="Root Mean Squared Error (RMSE)", color="#e65100", alpha=0.85)

    ax.set_ylabel("Error in AQI Units", fontsize=11, fontweight="bold")
    ax.set_title("Prediction Error by Monitoring Station Density Group", fontsize=12, fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{g} Density\n(n={s})" for g, s in zip(groups, samples)], fontsize=10)
    ax.legend(frameon=True)

    ax.bar_label(bars1, fmt="%.2f", padding=3, fontweight="bold")
    ax.bar_label(bars2, fmt="%.2f", padding=3, fontweight="bold")

    # Annotate Fairness Gap
    gap = fairness_results["fairness_gap"]
    ax.text(
        0.5, 0.92,
        f"Fairness Gap: +{gap:.2f} AQI (Low vs. High)",
        transform=ax.transAxes,
        ha="center",
        bbox=dict(boxstyle="round,pad=0.4", fc="#fff9c4", ec="#fbc02d", lw=1.2),
        fontweight="bold",
        fontsize=10
    )

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[✓] Group MAE comparison plot saved to: {output_path}")

def plot_error_distribution_by_group(test_eval_df: pd.DataFrame, output_path: Path):
    """Generates boxplot and KDE distribution of absolute prediction errors across monitoring groups."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

    palette = {"High": "#2e7d32", "Medium": "#f9a825", "Low": "#c62828"}

    # Subplot 1: Boxplot of absolute errors
    sns.boxplot(
        data=test_eval_df,
        x="monitoring_density_category",
        y="absolute_error",
        order=["High", "Medium", "Low"],
        palette=palette,
        ax=axes[0],
        width=0.45,
        boxprops=dict(alpha=0.8)
    )
    axes[0].set_title("Absolute Error Distribution by Monitoring Tier", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Monitoring Density Group", fontsize=11, fontweight="bold")
    axes[0].set_ylabel("Absolute Error (|Actual - Pred|)", fontsize=11, fontweight="bold")

    # Subplot 2: KDE distributions
    for grp in ["High", "Medium", "Low"]:
        sub = test_eval_df[test_eval_df["monitoring_density_category"] == grp]
        sns.kdeplot(
            sub["absolute_error"],
            ax=axes[1],
            label=f"{grp} Density (n={len(sub)})",
            color=palette[grp],
            linewidth=2.0
        )
    axes[1].set_title("Kernel Density of Absolute Errors", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Absolute Error in AQI Units", fontsize=11, fontweight="bold")
    axes[1].set_ylabel("Density", fontsize=11, fontweight="bold")
    axes[1].legend(frameon=True)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[✓] Error distribution plot saved to: {output_path}")

def run_fairness_analysis() -> Dict[str, Any]:
    """Runs complete fairness analysis suite and persists outputs."""
    print("[*] Running Fairness Evaluation & Environmental Equity Analysis...")
    test_eval_path = PROCESSED_DATA_PATH.parent / "test_evaluation_data.csv"
    if not test_eval_path.exists():
        raise FileNotFoundError(f"Test evaluation data not found at {test_eval_path}. Run train_model.py first.")

    df = pd.read_csv(test_eval_path)
    fairness_results = compute_group_fairness_metrics(df)

    # Save JSON metrics
    with open(FAIRNESS_METRICS_PATH, "w") as f:
        json.dump(fairness_results, f, indent=4)
    print(f"[✓] Saved fairness metrics to: {FAIRNESS_METRICS_PATH}")

    # Generate figures
    plot_fairness_mae_comparison(fairness_results, FIGURES_DIR / "fairness_mae_comparison.png")
    plot_error_distribution_by_group(df, FIGURES_DIR / "error_distribution_by_group.png")

    print("\n=== Fairness Evaluation Summary ===")
    print(f"High-Density MAE   : {fairness_results['groups']['High']['MAE']} (n={fairness_results['groups']['High']['sample_size']})")
    print(f"Medium-Density MAE : {fairness_results['groups']['Medium']['MAE']} (n={fairness_results['groups']['Medium']['sample_size']})")
    print(f"Low-Density MAE    : {fairness_results['groups']['Low']['MAE']} (n={fairness_results['groups']['Low']['sample_size']})")
    print(f"Fairness Gap       : +{fairness_results['fairness_gap']} AQI points ({fairness_results['relative_disparity_percent']}%)")
    print(f"Interpretation     : {fairness_results['interpretation']}")

    return fairness_results

if __name__ == "__main__":
    run_fairness_analysis()
