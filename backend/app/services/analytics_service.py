from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
import numpy as np

from app.models.company import Company

from app.ml.pipeline.predictor import Predictor
from app.ml.explainability.shap_engine import load_global_shap


FEATURE_LABEL_MAP = {
    "process_redesign_score": "Process redesign quality",
    "exec_alignment_score": "Executive alignment",
    "change_mgmt_score": "Change management",
    "data_quality_score": "Data quality",
    "talent_score": "Talent & AI skills",
    "governance_score": "AI governance",
    "culture_score": "Culture readiness",
    "integration_depth_score": "Integration depth",
    "ai_investment_m": "Investment amount ($M)",
    "pilot_count": "Number of AI pilots",
    "capability_composite": "Capability composite",
    "org_readiness_score": "Org readiness (causal-weighted)",
    "synergy_index": "Process × Exec synergy",
    "weak_link_score": "Weakest capability (bottleneck)",
    "investment_efficiency": "Investment efficiency",
    "pilot_fatigue_index": "Pilot fatigue",
}


def get_overview_stats(db: Session) -> dict:
    total = db.query(func.count(Company.id)).scalar() or 0
    avg_roi = db.query(func.avg(Company.roi_pct)).scalar() or 0
    neg_count = db.query(func.count(Company.id)).filter(Company.roi_pct < 0).scalar() or 0
    hp_count = db.query(func.count(Company.id)).filter(Company.capability_tier == "High Performer").scalar() or 0

    all_roi = sorted([r[0] for r in db.query(Company.roi_pct).all()])
    n = len(all_roi)
    median_roi = (all_roi[n // 2] if n % 2 == 1 else (all_roi[n // 2 - 1] + all_roi[n // 2]) / 2) if n > 0 else 0

    tier_rows = db.query(
        Company.capability_tier,
        func.count(Company.id),
        func.avg(Company.roi_pct),
        func.avg(Company.ai_investment_m),
        func.avg(Company.pilot_count),
        func.avg(Company.capability_composite),
    ).group_by(Company.capability_tier).all()

    tier_stats = [
        {
            "capability_tier": r[0], "count": r[1],
            "avg_roi": round(r[2] or 0, 2),
            "avg_investment": round(r[3] or 0, 2),
            "avg_pilots": round(r[4] or 0, 2),
            "pct_of_total": round((r[1] / total * 100) if total else 0, 1),
            "avg_composite": round(r[5] or 0, 2),
        }
        for r in tier_rows
    ]

    industry_rows = db.query(
        Company.industry,
        func.count(Company.id),
        func.avg(Company.roi_pct),
        func.avg(Company.ai_investment_m),
        func.avg(Company.capability_composite),
    ).group_by(Company.industry).all()

    industry_stats = []
    for r in industry_rows:
        ind = r[0]
        ind_total = r[1]
        hp_in_ind = db.query(func.count(Company.id)).filter(
            Company.industry == ind, Company.capability_tier == "High Performer"
        ).scalar() or 0
        industry_stats.append({
            "industry": ind, "count": ind_total,
            "avg_roi": round(r[2] or 0, 2),
            "avg_investment": round(r[3] or 0, 2),
            "high_performer_pct": round((hp_in_ind / ind_total * 100) if ind_total else 0, 1),
            "avg_composite": round(r[4] or 0, 2),
        })

    # Feature importance — try SHAP first, fallback to model importances
    shap_global = load_global_shap()
    shap_available = shap_global is not None

    if shap_global and shap_global.get("global_importance"):
        feature_importance = [
            {
                "feature": f["feature"],
                "label": FEATURE_LABEL_MAP.get(f["feature"], f["feature"]),
                "importance": round(f["importance_pct"], 2),
                "mean_abs_shap": round(f["mean_abs_shap"], 4),
            }
            for f in shap_global["global_importance"][:12]
        ]
    else:
        try:
            meta = Predictor.get().get_meta()
            fi = meta.get("feature_importance", {})
            feature_importance = sorted([
                {"feature": k, "label": FEATURE_LABEL_MAP.get(k, k), "importance": round(v, 2), "mean_abs_shap": None}
                for k, v in fi.items()
            ], key=lambda x: -x["importance"])[:12]
        except Exception:
            feature_importance = []

    return {
        "total_companies": total,
        "high_performer_pct": round((hp_count / total * 100) if total else 0, 1),
        "avg_roi": round(avg_roi, 1),
        "median_roi": round(median_roi, 1),
        "negative_roi_pct": round((neg_count / total * 100) if total else 0, 1),
        "tier_stats": tier_stats,
        "industry_stats": industry_stats,
        "feature_importance": feature_importance,
        "shap_available": shap_available,
    }


def get_scatter_data(db: Session, x_axis: str = "process_redesign_score") -> dict:
    valid = {c.key for c in Company.__table__.columns}
    if x_axis not in valid:
        x_axis = "process_redesign_score"

    rows = db.query(
        Company.company_id, Company.industry, Company.capability_tier,
        getattr(Company, x_axis), Company.roi_pct
    ).filter(Company.year == 2024).all()

    return {
        "x_axis": x_axis,
        "y_axis": "roi_pct",
        "points": [
            {"company_id": r[0], "industry": r[1], "tier": r[2],
             "x": round(r[3] or 0, 2), "y": round(r[4] or 0, 1), "roi_pct": round(r[4] or 0, 1)}
            for r in rows if r[3] is not None
        ],
    }


def get_model_leaderboard() -> dict:
    from app.ml.pipeline.model_registry import load_leaderboard
    from app.ml.evaluation.model_evaluator import model_comparison_summary
    lb = load_leaderboard()
    return model_comparison_summary(lb)


def get_shap_global() -> Optional[dict]:
    return load_global_shap()


def get_causal_effects() -> Optional[list]:
    from app.ml.causal.causal_engine import load_causal_results
    return load_causal_results()
