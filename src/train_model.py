"""
Supervised Regression Model Training Pipeline
Trains, validates, and compares Linear Regression, Random Forest, and Gradient Boosting Regressors
for localized AQI prediction with zero data leakage.
"""

import json
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, Any, Tuple
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import (
    PROCESSED_DATA_PATH,
    BEST_MODEL_PATH,
    PREPROCESSOR_PATH,
    MODEL_METADATA_PATH,
    MODEL_METRICS_PATH,
    RANDOM_SEED,
    FEATURE_COLUMNS,
    CATEGORICAL_FEATURES,
    TARGET_FEATURE,
)

from sklearn.model_selection import train_test_split, KFold, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

def build_preprocessor() -> ColumnTransformer:
    """
    Constructs a ColumnTransformer to handle numerical scaling and categorical encoding.
    """
    numeric_transformer = StandardScaler()
    categorical_transformer = OneHotEncoder(drop="first", sparse_output=False, handle_unknown="ignore")

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, FEATURE_COLUMNS),
            ("cat", categorical_transformer, CATEGORICAL_FEATURES),
        ]
    )
    return preprocessor

def evaluate_predictions(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Computes standard regression performance metrics."""
    mae = mean_absolute_error(y_true, y_pred)
    rmse = root_mean_squared_error(y_true, y_pred)
    r2 = r2_score(y_true, y_pred)
    return {
        "MAE": round(float(mae), 4),
        "RMSE": round(float(rmse), 4),
        "R2": round(float(r2), 4),
    }

def train_and_evaluate_models() -> Tuple[Any, Any, Dict[str, Any]]:
    """
    Executes training and comparative benchmarking of multiple regression algorithms.
    """
    print("[*] Loading processed dataset...")
    if not PROCESSED_DATA_PATH.exists():
        raise FileNotFoundError(f"Processed dataset not found at {PROCESSED_DATA_PATH}. Run feature_engineering.py first.")

    df = pd.read_csv(PROCESSED_DATA_PATH)

    # All predictive features
    all_features = FEATURE_COLUMNS + CATEGORICAL_FEATURES
    X = df[all_features].copy()
    y = df[TARGET_FEATURE].values

    # Stratified/reproducible split keeping locality distribution balanced
    X_train, X_test, y_train, y_test, idx_train, idx_test = train_test_split(
        X, y, df.index, test_size=0.20, random_state=RANDOM_SEED, stratify=df["monitoring_density_category"]
    )

    print(f"[*] Training samples: {len(X_train)} | Test samples: {len(X_test)}")

    # Fit preprocessor strictly on training data
    preprocessor = build_preprocessor()
    X_train_trans = preprocessor.fit_transform(X_train)
    X_test_trans = preprocessor.transform(X_test)

    # Get feature names after transformation
    cat_feature_names = list(
        preprocessor.named_transformers_["cat"].get_feature_names_out(CATEGORICAL_FEATURES)
    )
    transformed_feature_names = FEATURE_COLUMNS + cat_feature_names

    # Candidate Regressors
    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=120, max_depth=14, min_samples_split=4, random_state=RANDOM_SEED, n_jobs=-1
        ),
        "Gradient Boosting Regressor": GradientBoostingRegressor(
            n_estimators=120, max_depth=5, learning_rate=0.08, subsample=0.85, random_state=RANDOM_SEED
        ),
    }

    results = {}
    fitted_models = {}

    print("\n--- Model Benchmark Training ---")
    for name, model in models.items():
        print(f"[*] Training {name}...")
        model.fit(X_train_trans, y_train)
        fitted_models[name] = model

        # In-sample performance
        train_preds = model.predict(X_train_trans)
        train_metrics = evaluate_predictions(y_train, train_preds)

        # Out-of-sample test performance
        test_preds = model.predict(X_test_trans)
        test_metrics = evaluate_predictions(y_test, test_preds)

        # 5-Fold Cross-Validation on training set
        kf = KFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
        cv_scores = cross_val_score(model, X_train_trans, y_train, cv=kf, scoring="neg_mean_absolute_error")
        cv_mae = round(float(-np.mean(cv_scores)), 4)

        results[name] = {
            "train": train_metrics,
            "test": test_metrics,
            "cv_mae": cv_mae,
        }
        print(f"    Train MAE: {train_metrics['MAE']} | Test MAE: {test_metrics['MAE']} | Test R²: {test_metrics['R2']} | 5-Fold CV MAE: {cv_mae}")

    # Select Best Model based on Test MAE
    best_model_name = min(results, key=lambda k: results[k]["test"]["MAE"])
    best_model = fitted_models[best_model_name]
    best_test_metrics = results[best_model_name]["test"]

    print(f"\n[🏆] Best Model Selected: {best_model_name} (Test MAE: {best_test_metrics['MAE']}, R²: {best_test_metrics['R2']})")

    # Serialize Best Model and Preprocessor
    joblib.dump(best_model, BEST_MODEL_PATH)
    joblib.dump(preprocessor, PREPROCESSOR_PATH)
    print(f"[✓] Saved best model to: {BEST_MODEL_PATH}")
    print(f"[✓] Saved preprocessor to: {PREPROCESSOR_PATH}")

    # Metadata and Metrics Storage
    metadata = {
        "model_name": best_model_name,
        "selected_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "random_seed": RANDOM_SEED,
        "num_training_samples": len(X_train),
        "num_test_samples": len(X_test),
        "raw_features": FEATURE_COLUMNS,
        "categorical_features": CATEGORICAL_FEATURES,
        "transformed_features": transformed_feature_names,
        "best_metrics": best_test_metrics,
    }

    with open(MODEL_METADATA_PATH, "w") as f:
        json.dump(metadata, f, indent=4)
    print(f"[✓] Saved model metadata to: {MODEL_METADATA_PATH}")

    with open(MODEL_METRICS_PATH, "w") as f:
        json.dump(results, f, indent=4)
    print(f"[✓] Saved model comparison metrics to: {MODEL_METRICS_PATH}")

    # Save test set evaluation DataFrame for downstream fairness analysis and diagnostics
    test_eval_df = df.loc[idx_test].copy()
    test_eval_df["predicted_aqi"] = np.round(best_model.predict(X_test_trans), 2)
    test_eval_df["absolute_error"] = np.round(np.abs(test_eval_df["aqi"] - test_eval_df["predicted_aqi"]), 2)
    test_eval_df["residual"] = np.round(test_eval_df["aqi"] - test_eval_df["predicted_aqi"], 2)
    
    test_eval_path = PROCESSED_DATA_PATH.parent / "test_evaluation_data.csv"
    test_eval_df.to_csv(test_eval_path, index=False)
    print(f"[✓] Saved test evaluation data with predictions to: {test_eval_path}")

    return best_model, preprocessor, results

if __name__ == "__main__":
    train_and_evaluate_models()
