"""
ML Laboratory endpoints
Exposed for the Model Lab page in the frontend.
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pathlib import Path
import joblib
import numpy as np

from app.core.config import settings

router = APIRouter()
MODEL_DIR = Path(settings.MODEL_DIR)


@router.get("/leaderboard")
def get_leaderboard():
    lb_path = MODEL_DIR / "leaderboard.joblib"
    if not lb_path.exists():
        raise HTTPException(status_code=404, detail="No leaderboard found. Run training.")
    lb = joblib.load(lb_path)
    from app.ml.evaluation.model_evaluator import model_comparison_summary
    return model_comparison_summary(lb)


@router.get("/champion/meta")
def champion_meta():
    meta_path = MODEL_DIR / "champion_meta.joblib"
    if not meta_path.exists():
        raise HTTPException(status_code=404, detail="Champion model not trained yet.")
    meta = joblib.load(meta_path)
    return {k: v for k, v in meta.items() if k != "model_object"}


@router.get("/champion/feature-importance")
def feature_importance():
    meta_path = MODEL_DIR / "champion_meta.joblib"
    if not meta_path.exists():
        raise HTTPException(status_code=404, detail="Champion model not trained yet.")
    meta = joblib.load(meta_path)
    fi = meta.get("feature_importance", {})
    from app.ml.pipeline.predictor import FEATURE_LABELS
    return {
        "feature_importance": sorted([
            {"feature": k, "label": FEATURE_LABELS.get(k, k), "importance_pct": round(v, 3)}
            for k, v in fi.items()
        ], key=lambda x: -x["importance_pct"]),
        "model_name": meta.get("model_name"),
        "r2_test": meta.get("r2_test"),
    }


@router.get("/shap/global")
def shap_global():
    from app.ml.explainability.shap_engine import load_global_shap
    result = load_global_shap()
    if not result:
        raise HTTPException(status_code=404, detail="SHAP not computed. Run training.")
    return result


@router.get("/causal/effects")
def causal_effects():
    from app.ml.causal.causal_engine import load_causal_results
    result = load_causal_results()
    if not result:
        raise HTTPException(status_code=404, detail="Causal effects not computed.")
    return {"effects": result}


@router.get("/residuals")
def residuals():
    res_path = MODEL_DIR / "residuals.joblib"
    if not res_path.exists():
        raise HTTPException(status_code=404, detail="Residuals not saved.")
    return joblib.load(res_path)


@router.post("/retrain")
def trigger_retrain(background_tasks: BackgroundTasks):
    """Trigger a full retrain in the background."""
    def _retrain():
        try:
            from app.db.seed import retrain_only
            retrain_only()
        except Exception as e:
            print(f"Background retrain failed: {e}")

    background_tasks.add_task(_retrain)
    return {"status": "Retraining started in background. Check /ml/leaderboard in ~60s."}


@router.get("/features/engineering")
def feature_engineering_info():
    """Return documentation of all engineered features."""
    from app.ml.pipeline.features import ALL_FEATURES, CAUSAL_WEIGHTS
    return {
        "total_features": len(ALL_FEATURES),
        "raw_features": 10,
        "engineered_features": len(ALL_FEATURES) - 10,
        "feature_groups": {
            "raw_capability": ["process_redesign_score", "exec_alignment_score", "change_mgmt_score",
                               "data_quality_score", "talent_score", "governance_score",
                               "culture_score", "integration_depth_score"],
            "investment": ["ai_investment_m", "pilot_count"],
            "composite_scores": ["capability_composite", "org_readiness_score", "synergy_index", "top2_synergy"],
            "investment_derived": ["investment_efficiency", "pilot_fatigue_index", "investment_per_pilot", "log_investment"],
            "threshold_features": ["capability_above_threshold", "weak_link_score", "strong_link_score",
                                   "capability_variance", "capability_momentum"],
            "non_linear_transforms": ["process_sq", "exec_sqrt", "data_talent_product", "change_exec_ratio"],
        },
        "causal_weights": CAUSAL_WEIGHTS,
        "description": (
            "27 features total: 10 raw inputs + 17 engineered. "
            "Engineered features encode domain knowledge: synergy (process×exec interaction), "
            "bottleneck theory (weak_link), diminishing returns (sqrt transforms), "
            "pilot fatigue (log-decay penalty), and causal weighting from published research."
        ),
    }
