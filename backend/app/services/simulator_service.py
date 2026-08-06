from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from app.models.company import Company
from app.models.simulation import SimulationResult
from app.schemas.simulator import SimulatorInput
from app.ml.pipeline.predictor import Predictor


def run_simulation(db: Session, payload: SimulatorInput, user_id: Optional[int] = None) -> dict:
    predictor = Predictor.get()
    inputs = payload.model_dump(exclude={"session_id", "include_shap", "include_causal"})
    result = predictor.predict(inputs)

    tier = result["predicted_tier"]

    # Peer comparison (same tier)
    peer = db.query(
        func.avg(Company.process_redesign_score),
        func.avg(Company.exec_alignment_score),
        func.avg(Company.change_mgmt_score),
        func.avg(Company.data_quality_score),
        func.avg(Company.talent_score),
        func.avg(Company.roi_pct),
        func.avg(Company.capability_composite),
    ).filter(Company.capability_tier == tier, Company.year == 2024).first()

    peer_comparison = {
        "tier": tier,
        "avg_process_redesign": round(peer[0] or 0, 2),
        "avg_exec_alignment": round(peer[1] or 0, 2),
        "avg_change_mgmt": round(peer[2] or 0, 2),
        "avg_data_quality": round(peer[3] or 0, 2),
        "avg_talent": round(peer[4] or 0, 2),
        "avg_roi": round(peer[5] or 0, 2),
        "avg_composite": round(peer[6] or 0, 2),
    }

    # Benchmark (High Performer)
    hp = db.query(
        func.avg(Company.process_redesign_score),
        func.avg(Company.exec_alignment_score),
        func.avg(Company.change_mgmt_score),
        func.avg(Company.data_quality_score),
        func.avg(Company.talent_score),
        func.avg(Company.roi_pct),
    ).filter(Company.capability_tier == "High Performer", Company.year == 2024).first()

    benchmark = {
        "tier": "High Performer",
        "avg_process_redesign": round(hp[0] or 9.0, 2),
        "avg_exec_alignment": round(hp[1] or 9.0, 2),
        "avg_change_mgmt": round(hp[2] or 8.0, 2),
        "avg_data_quality": round(hp[3] or 8.0, 2),
        "avg_talent": round(hp[4] or 8.0, 2),
        "avg_roi": round(hp[5] or 120.0, 2),
    }

    # Recommendation
    gaps = result.get("gap_analysis", [])
    if gaps:
        top = gaps[0]
        recommendation = (
            f"Your highest-impact lever is {top['label']} "
            f"(currently {top['current_score']}/10, importance {top['importance_pct']:.1f}%). "
            f"Closing this gap to {top['target_score']}/10 could add "
            f"~{top['estimated_roi_uplift']}% to your ROI. "
            f"Your predicted ROI of {result['predicted_roi']}% sits in the "
            f"80% confidence interval [{result['roi_lower_80']}%, {result['roi_upper_80']}%]."
        )
    else:
        recommendation = "Your capability scores are near optimal. Focus on sustaining excellence."

    # SHAP local explanation (optional, expensive)
    shap_waterfall = None
    if payload.include_shap:
        try:
            import numpy as np
            import joblib
            from pathlib import Path
            from app.core.config import settings
            from app.ml.explainability.shap_engine import compute_local_shap
            from app.ml.pipeline.features import engineer_single

            feat_df = engineer_single(inputs)
            features_used = predictor.meta.get("features_used", [])
            available = [f for f in features_used if f in feat_df.columns]
            x_single = feat_df[available].values.flatten()

            sample_path = Path(settings.MODEL_DIR) / "X_train_sample.joblib"
            X_bg = joblib.load(sample_path) if sample_path.exists() else np.random.randn(50, len(available))

            shap_result = compute_local_shap(predictor.model, x_single, available, X_bg)
            shap_waterfall = shap_result.get("waterfall")
        except Exception as e:
            shap_waterfall = None

    # Causal counterfactual (optional)
    causal_cf = None
    if payload.include_causal:
        try:
            from app.ml.causal.causal_engine import compute_counterfactual
            import pandas as pd
            from app.models.company import Company as CompanyModel
            df_sample = pd.read_sql(
                db.query(CompanyModel).filter(CompanyModel.year == 2024).limit(500).statement,
                db.bind
            )
            next_tier = {
                "Lagging": "Experimenting",
                "Experimenting": "Scaling",
                "Scaling": "High Performer",
                "High Performer": "High Performer",
            }.get(tier, "Scaling")
            causal_cf = compute_counterfactual(df_sample, inputs, next_tier)
        except Exception:
            causal_cf = None

    # Persist
    record = SimulationResult(
        user_id=user_id,
        session_id=payload.session_id,
        **{k: v for k, v in inputs.items() if k in SimulationResult.__table__.columns.keys()},
        engineered_features=result.get("engineered_features"),
        predicted_roi=result["predicted_roi"],
        roi_lower_80=result["roi_lower_80"],
        roi_upper_80=result["roi_upper_80"],
        roi_lower_95=result["roi_lower_95"],
        roi_upper_95=result["roi_upper_95"],
        predicted_tier=tier,
        model_used=result["model_used"],
        shap_values=shap_waterfall,
        gap_analysis=[g for g in gaps],
        causal_effects=causal_cf,
    )
    db.add(record)
    db.commit()

    return {
        **result,
        "peer_comparison": peer_comparison,
        "benchmark": benchmark,
        "recommendation": recommendation,
        "shap_waterfall": shap_waterfall,
        "causal_counterfactual": causal_cf,
    }


def get_simulation_history(db: Session, user_id: Optional[int] = None,
                           session_id: Optional[str] = None, limit: int = 20):
    q = db.query(SimulationResult)
    if user_id:
        q = q.filter(SimulationResult.user_id == user_id)
    elif session_id:
        q = q.filter(SimulationResult.session_id == session_id)
    return q.order_by(SimulationResult.created_at.desc()).limit(limit).all()
