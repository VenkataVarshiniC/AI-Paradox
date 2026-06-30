from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from app.models.company import Company
from app.models.simulation import SimulationResult
from app.schemas.simulator import SimulatorInput
from app.ml.model_service import ROIPredictor


def run_simulation(db: Session, payload: SimulatorInput, user_id: Optional[int] = None) -> dict:
    predictor = ROIPredictor.get()
    inputs = payload.model_dump(exclude={"session_id"})
    result = predictor.predict(inputs)

    # Peer comparison: avg scores for companies in the same predicted tier
    tier = result["predicted_tier"]
    peer_row = (
        db.query(
            func.avg(Company.process_redesign_score),
            func.avg(Company.exec_alignment_score),
            func.avg(Company.change_mgmt_score),
            func.avg(Company.data_quality_score),
            func.avg(Company.talent_score),
            func.avg(Company.roi_pct),
        )
        .filter(Company.capability_tier == tier)
        .first()
    )
    peer_comparison = {
        "tier": tier,
        "avg_process_redesign": round(peer_row[0] or 0, 2),
        "avg_exec_alignment": round(peer_row[1] or 0, 2),
        "avg_change_mgmt": round(peer_row[2] or 0, 2),
        "avg_data_quality": round(peer_row[3] or 0, 2),
        "avg_talent": round(peer_row[4] or 0, 2),
        "avg_roi": round(peer_row[5] or 0, 2),
    }

    # Benchmark: High Performer averages
    hp_row = (
        db.query(
            func.avg(Company.process_redesign_score),
            func.avg(Company.exec_alignment_score),
            func.avg(Company.change_mgmt_score),
            func.avg(Company.data_quality_score),
            func.avg(Company.talent_score),
            func.avg(Company.roi_pct),
        )
        .filter(Company.capability_tier == "High Performer")
        .first()
    )
    benchmark = {
        "tier": "High Performer",
        "avg_process_redesign": round(hp_row[0] or 0, 2) if hp_row[0] else 9.0,
        "avg_exec_alignment": round(hp_row[1] or 0, 2) if hp_row[1] else 9.0,
        "avg_change_mgmt": round(hp_row[2] or 0, 2) if hp_row[2] else 8.0,
        "avg_data_quality": round(hp_row[3] or 0, 2) if hp_row[3] else 8.0,
        "avg_talent": round(hp_row[4] or 0, 2) if hp_row[4] else 8.0,
        "avg_roi": round(hp_row[5] or 0, 2) if hp_row[5] else 120.0,
    }

    if result["gap_analysis"]:
        top_gap = result["gap_analysis"][0]
        recommendation = (
            f"Your biggest opportunity is {top_gap['label']} "
            f"(currently {top_gap['current_score']}/10). Closing this gap could add "
            f"~{top_gap['roi_uplift_if_maxed']}% to your ROI."
        )
    else:
        recommendation = "Your capability scores are already near optimal across all dimensions."

    # Persist simulation
    sim_record = SimulationResult(
        user_id=user_id,
        session_id=payload.session_id,
        process_redesign_score=payload.process_redesign_score,
        exec_alignment_score=payload.exec_alignment_score,
        change_mgmt_score=payload.change_mgmt_score,
        data_quality_score=payload.data_quality_score,
        talent_score=payload.talent_score,
        governance_score=payload.governance_score,
        culture_score=payload.culture_score,
        integration_depth_score=payload.integration_depth_score,
        ai_investment_m=payload.ai_investment_m,
        pilot_count=payload.pilot_count,
        predicted_roi=result["predicted_roi"],
        predicted_tier=result["predicted_tier"],
        gap_analysis=result["gap_analysis"],
    )
    db.add(sim_record)
    db.commit()
    db.refresh(sim_record)

    return {
        "predicted_roi": result["predicted_roi"],
        "predicted_tier": result["predicted_tier"],
        "gap_analysis": result["gap_analysis"],
        "peer_comparison": peer_comparison,
        "benchmark": benchmark,
        "recommendation": recommendation,
    }


def get_simulation_history(db: Session, user_id: Optional[int] = None, session_id: Optional[str] = None, limit: int = 20):
    q = db.query(SimulationResult)
    if user_id:
        q = q.filter(SimulationResult.user_id == user_id)
    elif session_id:
        q = q.filter(SimulationResult.session_id == session_id)
    return q.order_by(SimulationResult.created_at.desc()).limit(limit).all()
