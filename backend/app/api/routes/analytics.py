from fastapi import APIRouter, Depends, Query, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.schemas.analytics import OverviewStats, ScatterData, LeaderboardOut
from app.services import analytics_service

router = APIRouter()


@router.get("/overview", response_model=OverviewStats)
def overview(db: Session = Depends(get_db)):
    return analytics_service.get_overview_stats(db)


@router.get("/scatter", response_model=ScatterData)
def scatter(x_axis: str = Query("process_redesign_score"), db: Session = Depends(get_db)):
    return analytics_service.get_scatter_data(db, x_axis=x_axis)


@router.get("/leaderboard", response_model=LeaderboardOut)
def leaderboard():
    result = analytics_service.get_model_leaderboard()
    if not result.get("models"):
        raise HTTPException(status_code=404, detail="No model runs found. Run training first.")
    return result


@router.get("/shap/global")
def shap_global():
    result = analytics_service.get_shap_global()
    if not result:
        raise HTTPException(status_code=404, detail="SHAP values not computed yet. Run training with SHAP enabled.")
    return result


@router.get("/causal/effects")
def causal_effects():
    result = analytics_service.get_causal_effects()
    if not result:
        raise HTTPException(status_code=404, detail="Causal effects not computed yet.")
    return {"effects": result}


@router.get("/causal/dag")
def causal_dag():
    """Return the causal DAG structure for frontend visualization."""
    return {
        "nodes": [
            {"id": "exec_alignment_score", "label": "Executive Alignment", "type": "capability"},
            {"id": "process_redesign_score", "label": "Process Redesign", "type": "capability"},
            {"id": "change_mgmt_score", "label": "Change Management", "type": "capability"},
            {"id": "data_quality_score", "label": "Data Quality", "type": "capability"},
            {"id": "talent_score", "label": "Talent & Skills", "type": "capability"},
            {"id": "governance_score", "label": "AI Governance", "type": "capability"},
            {"id": "culture_score", "label": "Culture", "type": "capability"},
            {"id": "ai_investment_m", "label": "AI Investment ($M)", "type": "input"},
            {"id": "pilot_count", "label": "Pilot Count", "type": "input"},
            {"id": "capability_composite", "label": "Capability Composite", "type": "latent"},
            {"id": "roi_pct", "label": "ROI %", "type": "outcome"},
        ],
        "edges": [
            {"from": "exec_alignment_score", "to": "process_redesign_score", "label": "enables"},
            {"from": "exec_alignment_score", "to": "change_mgmt_score", "label": "drives"},
            {"from": "exec_alignment_score", "to": "roi_pct", "label": "→"},
            {"from": "process_redesign_score", "to": "roi_pct", "label": "→"},
            {"from": "change_mgmt_score", "to": "roi_pct", "label": "→"},
            {"from": "data_quality_score", "to": "roi_pct", "label": "→"},
            {"from": "talent_score", "to": "process_redesign_score", "label": "enables"},
            {"from": "talent_score", "to": "roi_pct", "label": "→"},
            {"from": "governance_score", "to": "data_quality_score", "label": "improves"},
            {"from": "governance_score", "to": "roi_pct", "label": "→"},
            {"from": "culture_score", "to": "exec_alignment_score", "label": "shapes"},
            {"from": "culture_score", "to": "change_mgmt_score", "label": "enables"},
            {"from": "ai_investment_m", "to": "pilot_count", "label": "funds"},
            {"from": "ai_investment_m", "to": "roi_pct", "label": "→ (weak)"},
            {"from": "pilot_count", "to": "roi_pct", "label": "→ (diminishing)"},
            {"from": "capability_composite", "to": "roi_pct", "label": "determines"},
        ],
    }


@router.get("/trends/yearly")
def yearly_trends(db: Session = Depends(get_db)):
    """Year-over-year capability and ROI trends across the 3-year panel."""
    from sqlalchemy import func
    from app.models.company import Company

    rows = db.query(
        Company.year,
        func.avg(Company.roi_pct).label("avg_roi"),
        func.avg(Company.capability_composite).label("avg_composite"),
        func.avg(Company.process_redesign_score).label("avg_process"),
        func.avg(Company.exec_alignment_score).label("avg_exec"),
        func.count(Company.id).label("n"),
    ).group_by(Company.year).order_by(Company.year).all()

    return {
        "years": [r.year for r in rows],
        "avg_roi": [round(r.avg_roi or 0, 2) for r in rows],
        "avg_composite": [round(r.avg_composite or 0, 2) for r in rows],
        "avg_process": [round(r.avg_process or 0, 2) for r in rows],
        "avg_exec": [round(r.avg_exec or 0, 2) for r in rows],
        "n": [r.n for r in rows],
    }


@router.get("/distribution/roi")
def roi_distribution(db: Session = Depends(get_db), bins: int = Query(20, ge=5, le=50)):
    """ROI histogram data for distribution visualization."""
    import numpy as np
    from app.models.company import Company

    roi_values = [r[0] for r in db.query(Company.roi_pct).filter(Company.year == 2024).all()]
    if not roi_values:
        return {"bins": [], "counts": []}

    arr = np.array(roi_values)
    counts, bin_edges = np.histogram(arr, bins=bins)
    return {
        "bins": [round(float(b), 1) for b in bin_edges.tolist()],
        "counts": counts.tolist(),
        "mean": round(float(arr.mean()), 1),
        "median": round(float(np.median(arr)), 1),
        "std": round(float(arr.std()), 1),
        "pct_negative": round(float((arr < 0).mean() * 100), 1),
        "pct_above_50": round(float((arr > 50).mean() * 100), 1),
    }
