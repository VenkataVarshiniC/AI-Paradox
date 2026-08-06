from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.schemas.simulator import SimulatorInput, SimulatorResult, SimulationHistoryOut
from app.services import simulator_service

router = APIRouter()


@router.post("/predict", response_model=SimulatorResult)
def predict_roi(payload: SimulatorInput, db: Session = Depends(get_db)):
    return simulator_service.run_simulation(db, payload)


@router.get("/history", response_model=list[SimulationHistoryOut])
def history(
    session_id: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return simulator_service.get_simulation_history(db, session_id=session_id, limit=limit)
