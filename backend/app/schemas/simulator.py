from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class SimulatorInput(BaseModel):
    process_redesign_score: float = Field(..., ge=0, le=10)
    exec_alignment_score: float = Field(..., ge=0, le=10)
    change_mgmt_score: float = Field(..., ge=0, le=10)
    data_quality_score: float = Field(..., ge=0, le=10)
    talent_score: float = Field(..., ge=0, le=10)
    governance_score: float = Field(5.0, ge=0, le=10)
    culture_score: float = Field(5.0, ge=0, le=10)
    integration_depth_score: float = Field(5.0, ge=0, le=10)
    ai_investment_m: float = Field(..., ge=0)
    pilot_count: int = Field(..., ge=1)
    session_id: Optional[str] = None


class GapItem(BaseModel):
    feature: str
    label: str
    current_score: float
    max_score: float = 10.0
    importance_pct: float
    roi_uplift_if_maxed: float


class SimulatorResult(BaseModel):
    predicted_roi: float
    predicted_tier: str
    gap_analysis: List[GapItem]
    peer_comparison: dict  # avg scores for same tier
    benchmark: dict        # high performer avg scores
    recommendation: str


class SimulationHistoryOut(BaseModel):
    id: int
    predicted_roi: float
    predicted_tier: str
    created_at: datetime

    class Config:
        from_attributes = True
