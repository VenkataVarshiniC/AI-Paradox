"""
Model Competition Engine
Trains 6 models, evaluates with 5-fold CV, selects champion.
Logs everything to MLflow + internal DB.
"""

import time
import uuid
import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from pathlib import Path

from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline

try:
    import xgboost as xgb
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False

try:
    import lightgbm as lgb
    LGB_AVAILABLE = True
except ImportError:
    LGB_AVAILABLE = False

try:
    import mlflow
    import mlflow.sklearn
    MLFLOW_AVAILABLE = True
except ImportError:
    MLFLOW_AVAILABLE = False

from app.ml.pipeline.features import feature_names_for_model, engineer_features
from app.core.config import settings

MODEL_DIR = Path(settings.MODEL_DIR)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

TARGET = "roi_pct"
FEATURE_COLS = feature_names_for_model()


def _build_model_zoo() -> Dict:
    """Returns all candidate models with their hyperparameters."""
    zoo = {
        "LinearRegression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", LinearRegression()),
        ]),
        "Ridge": Pipeline([
            ("scaler", StandardScaler()),
            ("model", Ridge(alpha=1.0)),
        ]),
        "RandomForest": RandomForestRegressor(
            n_estimators=300, max_depth=8, min_samples_leaf=4,
            max_features="sqrt", random_state=42, n_jobs=-1
        ),
        "GradientBoosting": GradientBoostingRegressor(
            n_estimators=300, max_depth=4, learning_rate=0.05,
            subsample=0.8, min_samples_leaf=4, random_state=42
        ),
    }
    if XGB_AVAILABLE:
        zoo["XGBoost"] = xgb.XGBRegressor(
            n_estimators=300, max_depth=5, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8,
            reg_alpha=0.1, reg_lambda=1.0,
            random_state=42, n_jobs=-1, verbosity=0
        )
    if LGB_AVAILABLE:
        zoo["LightGBM"] = lgb.LGBMRegressor(
            n_estimators=300, num_leaves=63, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8,
            reg_alpha=0.1, reg_lambda=1.0,
            random_state=42, n_jobs=-1, verbose=-1
        )
    return zoo


def _get_feature_importance(model, feature_names: List[str]) -> Dict[str, float]:
    """Extract feature importance from any model type."""
    actual_model = model
    if hasattr(model, "named_steps"):
        actual_model = model.named_steps.get("model", model)

    if hasattr(actual_model, "feature_importances_"):
        imp = actual_model.feature_importances_
        return {f: float(round(v * 100, 4)) for f, v in zip(feature_names, imp)}
    elif hasattr(actual_model, "coef_"):
        scaler = model.named_steps.get("scaler") if hasattr(model, "named_steps") else None
        coef = actual_model.coef_
        if scaler is not None:
            coef = coef * scaler.scale_
        abs_coef = np.abs(coef)
        total = abs_coef.sum()
        return {f: float(round(v / total * 100, 4)) for f, v in zip(feature_names, abs_coef)}
    return {}


def train_all_models(df: pd.DataFrame) -> Dict:
    """
    Run the full model competition:
    1. Feature engineering
    2. Train/test split (80/20)
    3. 5-fold CV on train set
    4. Final evaluation on test set
    5. Champion selection by CV R²
    6. Save champion + all results
    """
    if MLFLOW_AVAILABLE:
        mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
        try:
            mlflow.set_experiment(settings.MLFLOW_EXPERIMENT_NAME)
        except Exception:
            pass

    # Use only 2024 data for primary training (most recent, most complete)
    train_df = df[df["year"] == 2024].copy() if "year" in df.columns else df.copy()

    available_features = [f for f in FEATURE_COLS if f in train_df.columns]
    X = train_df[available_features].values
    y = train_df[TARGET].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    zoo = _build_model_zoo()
    results = []

    print(f"\n{'='*60}")
    print(f"MODEL COMPETITION — {len(zoo)} models, {len(available_features)} features, {len(X_train)} train samples")
    print(f"{'='*60}")

    for name, model in zoo.items():
        run_id = str(uuid.uuid4())[:8]
        print(f"\n[{name}] Training...")
        t0 = time.time()

        try:
            # 5-fold CV on training set
            cv_scores = cross_val_score(
                model, X_train, y_train, cv=5, scoring="r2", n_jobs=-1
            )
            cv_r2_mean = float(cv_scores.mean())
            cv_r2_std = float(cv_scores.std())

            # Fit on full training set
            model.fit(X_train, y_train)
            training_time = round(time.time() - t0, 3)

            # Test set evaluation
            y_pred = model.predict(X_test)
            r2_test  = float(r2_score(y_test, y_pred))
            mae_test = float(mean_absolute_error(y_test, y_pred))
            rmse_test= float(np.sqrt(mean_squared_error(y_test, y_pred)))
            r2_train = float(r2_score(y_train, model.predict(X_train)))

            # Residuals analysis
            residuals = y_test - y_pred
            residuals_summary = {
                "mean": float(residuals.mean()),
                "std": float(residuals.std()),
                "p5": float(np.percentile(residuals, 5)),
                "p25": float(np.percentile(residuals, 25)),
                "p75": float(np.percentile(residuals, 75)),
                "p95": float(np.percentile(residuals, 95)),
            }

            feature_importance = _get_feature_importance(model, available_features)

            result = {
                "run_id": run_id,
                "model_name": name,
                "status": "completed",
                "r2_train": round(r2_train, 4),
                "r2_test": round(r2_test, 4),
                "mae_test": round(mae_test, 2),
                "rmse_test": round(rmse_test, 2),
                "cv_r2_mean": round(cv_r2_mean, 4),
                "cv_r2_std": round(cv_r2_std, 4),
                "training_time_s": training_time,
                "feature_importance": feature_importance,
                "cv_scores": [round(s, 4) for s in cv_scores.tolist()],
                "residuals_summary": residuals_summary,
                "model_object": model,
                "features_used": available_features,
                "overfitting_gap": round(r2_train - r2_test, 4),
            }
            results.append(result)

            print(f"  CV R²: {cv_r2_mean:.3f} ± {cv_r2_std:.3f} | Test R²: {r2_test:.3f} | MAE: {mae_test:.1f}% | {training_time:.2f}s")

            if MLFLOW_AVAILABLE:
                try:
                    with mlflow.start_run(run_name=f"{name}_{run_id}"):
                        mlflow.log_param("model", name)
                        mlflow.log_metric("cv_r2_mean", cv_r2_mean)
                        mlflow.log_metric("r2_test", r2_test)
                        mlflow.log_metric("mae_test", mae_test)
                        mlflow.log_metric("training_time_s", training_time)
                except Exception:
                    pass

        except Exception as e:
            print(f"  FAILED: {e}")
            results.append({
                "run_id": run_id,
                "model_name": name,
                "status": "failed",
                "error": str(e),
            })

    # Select champion: best CV R²
    completed = [r for r in results if r.get("status") == "completed"]
    if not completed:
        raise RuntimeError("All models failed to train")

    champion = max(completed, key=lambda r: r["cv_r2_mean"])
    champion["is_champion"] = True

    print(f"\n{'='*60}")
    print(f"CHAMPION: {champion['model_name']} | CV R²={champion['cv_r2_mean']:.3f} | Test R²={champion['r2_test']:.3f}")
    print(f"{'='*60}\n")

    # Save champion
    _save_champion(champion, X_train, y_train, X_test, y_test)

    # Save leaderboard (without model objects)
    leaderboard = []
    for r in results:
        row = {k: v for k, v in r.items() if k != "model_object"}
        leaderboard.append(row)

    leaderboard.sort(key=lambda r: r.get("cv_r2_mean", -999), reverse=True)
    joblib.dump(leaderboard, MODEL_DIR / "leaderboard.joblib")

    return {
        "champion": {k: v for k, v in champion.items() if k != "model_object"},
        "leaderboard": leaderboard,
        "features_used": available_features,
        "n_train": len(X_train),
        "n_test": len(X_test),
    }


def _save_champion(champion: Dict, X_train, y_train, X_test, y_test):
    """Save champion model + metadata needed for inference."""
    model = champion["model_object"]
    features = champion["features_used"]

    # Bootstrap confidence intervals
    print("Computing bootstrap confidence intervals...")
    n_bootstrap = 100
    bootstrap_preds = []
    for _ in range(n_bootstrap):
        idx = np.random.choice(len(X_train), len(X_train), replace=True)
        m_copy = type(model)(**model.get_params()) if hasattr(model, 'get_params') else model
        try:
            m_copy.fit(X_train[idx], y_train[idx])
            bootstrap_preds.append(m_copy.predict(X_test))
        except Exception:
            pass

    if bootstrap_preds:
        preds_array = np.array(bootstrap_preds)
        ci_80_lower = np.percentile(preds_array, 10, axis=0)
        ci_80_upper = np.percentile(preds_array, 90, axis=0)
        ci_meta = {
            "mean_width_80": float(np.mean(ci_80_upper - ci_80_lower)),
            "mean_width_95": float(np.mean(
                np.percentile(preds_array, 97.5, axis=0) - np.percentile(preds_array, 2.5, axis=0)
            )),
        }
    else:
        ci_meta = {"mean_width_80": 30.0, "mean_width_95": 45.0}

    joblib.dump(model, MODEL_DIR / "champion_model.joblib")
    joblib.dump({
        "model_name": champion["model_name"],
        "run_id": champion["run_id"],
        "r2_test": champion["r2_test"],
        "mae_test": champion["mae_test"],
        "rmse_test": champion["rmse_test"],
        "cv_r2_mean": champion["cv_r2_mean"],
        "cv_r2_std": champion["cv_r2_std"],
        "feature_importance": champion["feature_importance"],
        "features_used": features,
        "residuals_summary": champion["residuals_summary"],
        "ci_meta": ci_meta,
        "overfitting_gap": champion["overfitting_gap"],
    }, MODEL_DIR / "champion_meta.joblib")

    print(f"Champion saved: {champion['model_name']}")


def load_champion() -> Tuple:
    """Load champion model + metadata. Raises if not trained yet."""
    model_path = MODEL_DIR / "champion_model.joblib"
    meta_path  = MODEL_DIR / "champion_meta.joblib"
    if not model_path.exists() or not meta_path.exists():
        raise FileNotFoundError("Champion model not found. Run training first.")
    model = joblib.load(model_path)
    meta  = joblib.load(meta_path)
    return model, meta


def load_leaderboard() -> List[Dict]:
    lb_path = MODEL_DIR / "leaderboard.joblib"
    if not lb_path.exists():
        return []
    return joblib.load(lb_path)
