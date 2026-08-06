from pydantic import BaseModel, Field
from typing import Optional, List, Dict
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
    include_shap: bool = False
    include_causal: bool = False


class GapItem(BaseModel):
    feature: str
    label: str
    current_score: float
    target_score: float
    gap: float
    importance_pct: float
    estimated_roi_uplift: float


class SimulatorResult(BaseModel):
    predicted_roi: float
    roi_lower_80: float
    roi_upper_80: float
    roi_lower_95: float
    roi_upper_95: float
    predicted_tier: str
    capability_composite: float
    model_used: str
    model_r2: Optional[float] = None
    gap_analysis: List[GapItem]
    peer_comparison: Dict
    benchmark: Dict
    recommendation: str
    shap_waterfall: Optional[List[Dict]] = None
    causal_counterfactual: Optional[Dict] = None
    engineered_features: Optional[Dict] = None

    model_config = {"protected_namespaces": ()}


class SimulationHistoryOut(BaseModel):
    id: int
    predicted_roi: float
    predicted_tier: str
    model_used: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True, "protected_namespaces": ()}
