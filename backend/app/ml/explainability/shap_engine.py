"""
SHAP Explainability Engine
Provides both global (dataset-level) and local (per-company) explanations.
Uses TreeExplainer for tree models, LinearExplainer for linear models.
"""

import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    print("WARNING: SHAP not available. Install shap for explainability features.")

from app.core.config import settings

MODEL_DIR = Path(settings.MODEL_DIR)
SHAP_CACHE_PATH = MODEL_DIR / "shap_global.joblib"


def _get_explainer(model, X_background: np.ndarray):
    """Select appropriate SHAP explainer based on model type."""
    if not SHAP_AVAILABLE:
        return None

    model_type = type(model).__name__

    # Unwrap sklearn pipelines
    actual_model = model
    if hasattr(model, "named_steps"):
        actual_model = model.named_steps.get("model", model)
        # For linear models in pipelines, transform background data
        if "scaler" in model.named_steps:
            X_background = model.named_steps["scaler"].transform(X_background)

    actual_type = type(actual_model).__name__

    tree_types = {
        "RandomForestRegressor", "GradientBoostingRegressor",
        "XGBRegressor", "LGBMRegressor", "DecisionTreeRegressor",
        "ExtraTreesRegressor"
    }

    if actual_type in tree_types:
        return shap.TreeExplainer(actual_model)
    elif actual_type in {"LinearRegression", "Ridge", "Lasso"}:
        return shap.LinearExplainer(actual_model, X_background)
    else:
        # Fallback to KernelExplainer (slower but universal)
        background = shap.kmeans(X_background, 50)
        return shap.KernelExplainer(model.predict, background)


def compute_global_shap(
    model,
    X: np.ndarray,
    feature_names: List[str],
    max_samples: int = 300,
) -> Dict:
    """
    Compute global SHAP values across the dataset.
    Returns mean absolute SHAP per feature (global importance)
    and summary stats for violin/beeswarm plots.
    """
    if not SHAP_AVAILABLE:
        return _fallback_importance(model, feature_names)

    # Sample if large
    if len(X) > max_samples:
        idx = np.random.choice(len(X), max_samples, replace=False)
        X_sample = X[idx]
    else:
        X_sample = X

    # Handle pipeline transformations
    X_for_explainer = X_sample
    actual_model = model
    if hasattr(model, "named_steps"):
        actual_model = model.named_steps.get("model", model)
        if "scaler" in model.named_steps:
            X_for_explainer = model.named_steps["scaler"].transform(X_sample)

    try:
        explainer = _get_explainer(model, X_for_explainer)
        if explainer is None:
            return _fallback_importance(model, feature_names)

        shap_values = explainer.shap_values(X_for_explainer)

        if isinstance(shap_values, list):
            shap_values = shap_values[0]

        mean_abs = np.abs(shap_values).mean(axis=0)
        total = mean_abs.sum()

        global_importance = [
            {
                "feature": feature_names[i],
                "mean_abs_shap": float(round(mean_abs[i], 4)),
                "importance_pct": float(round(mean_abs[i] / total * 100, 2)),
                "mean_shap": float(round(shap_values[:, i].mean(), 4)),
                "std_shap": float(round(shap_values[:, i].std(), 4)),
                "positive_pct": float(round((shap_values[:, i] > 0).mean() * 100, 1)),
            }
            for i in range(len(feature_names))
        ]
        global_importance.sort(key=lambda x: -x["mean_abs_shap"])

        # Distribution data for beeswarm (sample of raw SHAP values per feature)
        distribution = {}
        for i, fname in enumerate(feature_names[:15]):  # top 15 features
            distribution[fname] = {
                "shap_values": [round(float(v), 3) for v in shap_values[:50, i].tolist()],
                "feature_values": [round(float(v), 3) for v in X_sample[:50, i].tolist()],
            }

        result = {
            "global_importance": global_importance,
            "distribution": distribution,
            "n_samples": len(X_sample),
            "base_value": float(explainer.expected_value) if hasattr(explainer, 'expected_value') else 0.0,
        }

        joblib.dump(result, SHAP_CACHE_PATH)
        return result

    except Exception as e:
        print(f"SHAP global computation failed: {e}")
        return _fallback_importance(model, feature_names)


def compute_local_shap(
    model,
    x_single: np.ndarray,
    feature_names: List[str],
    X_background: np.ndarray,
) -> Dict:
    """
    Compute SHAP values for a single company (local explanation).
    Returns waterfall data: which features pushed ROI up/down and by how much.
    """
    if not SHAP_AVAILABLE:
        return {"waterfall": [], "base_value": 0.0, "prediction": float(model.predict(x_single.reshape(1, -1))[0])}

    try:
        X_bg = X_background
        x_use = x_single.reshape(1, -1)

        actual_model = model
        if hasattr(model, "named_steps"):
            actual_model = model.named_steps.get("model", model)
            if "scaler" in model.named_steps:
                X_bg = model.named_steps["scaler"].transform(X_background)
                x_use = model.named_steps["scaler"].transform(x_single.reshape(1, -1))

        explainer = _get_explainer(model, X_bg)
        if explainer is None:
            return {"waterfall": [], "base_value": 0.0, "prediction": 0.0}

        shap_vals = explainer.shap_values(x_use)
        if isinstance(shap_vals, list):
            shap_vals = shap_vals[0]

        shap_vals = shap_vals.flatten()
        base_value = float(explainer.expected_value) if hasattr(explainer, 'expected_value') else 0.0

        waterfall = []
        for i, (fname, sv) in enumerate(zip(feature_names, shap_vals)):
            waterfall.append({
                "feature": fname,
                "value": float(round(x_single[i], 3)),
                "shap_value": float(round(sv, 3)),
                "direction": "positive" if sv > 0 else "negative",
                "abs_impact": float(round(abs(sv), 3)),
            })

        waterfall.sort(key=lambda x: -x["abs_impact"])

        prediction = float(model.predict(x_single.reshape(1, -1))[0])

        return {
            "waterfall": waterfall[:15],  # top 15 most impactful
            "base_value": round(base_value, 2),
            "prediction": round(prediction, 2),
            "sum_check": round(base_value + sum(w["shap_value"] for w in waterfall), 2),
        }

    except Exception as e:
        print(f"SHAP local computation failed: {e}")
        return {"waterfall": [], "base_value": 0.0, "prediction": 0.0, "error": str(e)}


def load_global_shap() -> Optional[Dict]:
    """Load cached global SHAP (expensive to recompute)."""
    if SHAP_CACHE_PATH.exists():
        return joblib.load(SHAP_CACHE_PATH)
    return None


def _fallback_importance(model, feature_names: List[str]) -> Dict:
    """Return model's built-in feature importance if SHAP unavailable."""
    actual = model
    if hasattr(model, "named_steps"):
        actual = model.named_steps.get("model", model)

    if hasattr(actual, "feature_importances_"):
        imp = actual.feature_importances_
        total = imp.sum()
        global_importance = [
            {"feature": f, "mean_abs_shap": float(v), "importance_pct": float(v/total*100), "mean_shap": float(v), "std_shap": 0.0, "positive_pct": 100.0}
            for f, v in zip(feature_names, imp)
        ]
        global_importance.sort(key=lambda x: -x["mean_abs_shap"])
        return {"global_importance": global_importance, "distribution": {}, "n_samples": 0, "base_value": 0.0}

    return {"global_importance": [], "distribution": {}, "n_samples": 0, "base_value": 0.0}
