from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.schemas.analytics import OverviewStats, ScatterData
from app.services import analytics_service

router = APIRouter()


@router.get("/overview", response_model=OverviewStats)
def overview(db: Session = Depends(get_db)):
    return analytics_service.get_overview_stats(db)


@router.get("/scatter", response_model=ScatterData)
def scatter(
    x_axis: str = Query("ai_investment_m"),
    db: Session = Depends(get_db),
):
    return analytics_service.get_scatter_data(db, x_axis=x_axis)
