from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user, oauth2_scheme
from app.schemas.simulator import SimulatorInput, SimulatorResult, SimulationHistoryOut
from app.services import simulator_service
from app.models.user import User
from fastapi import Request

router = APIRouter()


@router.post("/predict", response_model=SimulatorResult)
def predict_roi(payload: SimulatorInput, db: Session = Depends(get_db)):
    result = simulator_service.run_simulation(db, payload, user_id=None)
    return result


@router.get("/history", response_model=list[SimulationHistoryOut])
def simulation_history(
    session_id: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return simulator_service.get_simulation_history(db, session_id=session_id, limit=limit)
