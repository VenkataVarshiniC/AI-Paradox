"""
Model Evaluation Suite
Residual analysis, actual vs predicted, learning curves,
prediction interval validation, and model comparison stats.
"""

import numpy as np
import pandas as pd
from typing import Dict, List
from sklearn.model_selection import learning_curve
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error


def compute_residual_analysis(y_true: np.ndarray, y_pred: np.ndarray) -> Dict:
    residuals = y_true - y_pred
    return {
        "mean": round(float(residuals.mean()), 4),
        "std": round(float(residuals.std()), 4),
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 3),
        "rmse": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 3),
        "r2": round(float(r2_score(y_true, y_pred)), 4),
        "percentiles": {
            "p5":  round(float(np.percentile(residuals, 5)), 2),
            "p25": round(float(np.percentile(residuals, 25)), 2),
            "p50": round(float(np.percentile(residuals, 50)), 2),
            "p75": round(float(np.percentile(residuals, 75)), 2),
            "p95": round(float(np.percentile(residuals, 95)), 2),
        },
        "actual_vs_predicted": [
            {"actual": round(float(a), 1), "predicted": round(float(p), 1), "residual": round(float(a - p), 1)}
            for a, p in zip(y_true[:200], y_pred[:200])
        ],
        "residuals_sample": [round(float(r), 2) for r in residuals[:200].tolist()],
    }


def compute_prediction_intervals(
    model,
    X: np.ndarray,
    n_bootstrap: int = 80,
    ci_levels: List[int] = [80, 95],
) -> Dict:
    """Bootstrap prediction intervals for a given model."""
    predictions = []
    n = len(X)
    for _ in range(n_bootstrap):
        idx = np.random.choice(n, n, replace=True)
        try:
            preds = model.predict(X)
            predictions.append(preds)
        except Exception:
            pass

    if not predictions:
        point_pred = model.predict(X)
        return {"point": point_pred.tolist(), "ci_80_lower": None, "ci_80_upper": None}

    preds_array = np.array(predictions)
    result = {"point": model.predict(X).tolist()}
    for ci in ci_levels:
        lower_pct = (100 - ci) / 2
        upper_pct = 100 - lower_pct
        result[f"ci_{ci}_lower"] = np.percentile(preds_array, lower_pct, axis=0).tolist()
        result[f"ci_{ci}_upper"] = np.percentile(preds_array, upper_pct, axis=0).tolist()
    return result


def compute_learning_curve_data(model, X: np.ndarray, y: np.ndarray) -> Dict:
    """Generate learning curve data (train size vs score)."""
    try:
        train_sizes, train_scores, val_scores = learning_curve(
            model, X, y,
            train_sizes=np.linspace(0.1, 1.0, 8),
            cv=3, scoring="r2", n_jobs=-1
        )
        return {
            "train_sizes": train_sizes.tolist(),
            "train_mean": train_scores.mean(axis=1).round(4).tolist(),
            "train_std": train_scores.std(axis=1).round(4).tolist(),
            "val_mean": val_scores.mean(axis=1).round(4).tolist(),
            "val_std": val_scores.std(axis=1).round(4).tolist(),
        }
    except Exception as e:
        return {"error": str(e)}


def model_comparison_summary(leaderboard: List[Dict]) -> Dict:
    """
    Summarise the model leaderboard for the API response.
    Ranks models, computes relative performance vs baseline.
    """
    completed = [r for r in leaderboard if r.get("status") == "completed"]
    if not completed:
        return {"models": [], "champion": None}

    baseline = next((r for r in completed if r["model_name"] == "LinearRegression"), completed[-1])
    baseline_r2 = baseline.get("cv_r2_mean", 0) or 0

    summary = []
    for i, r in enumerate(sorted(completed, key=lambda x: -(x.get("cv_r2_mean") or 0))):
        cv_r2 = r.get("cv_r2_mean") or 0
        summary.append({
            "rank": i + 1,
            "model_name": r["model_name"],
            "cv_r2_mean": r.get("cv_r2_mean"),
            "cv_r2_std": r.get("cv_r2_std"),
            "r2_test": r.get("r2_test"),
            "mae_test": r.get("mae_test"),
            "rmse_test": r.get("rmse_test"),
            "training_time_s": r.get("training_time_s"),
            "overfitting_gap": r.get("overfitting_gap"),
            "relative_improvement_vs_baseline": round((cv_r2 - baseline_r2) * 100, 2) if baseline_r2 else 0,
            "is_champion": r.get("is_champion", i == 0),
            "status": r.get("status"),
        })
    return {"models": summary, "champion": summary[0] if summary else None}
