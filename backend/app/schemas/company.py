from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CompanyBase(BaseModel):
    industry: str
    company_size: str
    region: Optional[str] = None
    ai_investment_m: float = Field(..., ge=0)
    pilot_count: int = Field(..., ge=0)
    data_quality_score: float = Field(..., ge=0, le=10)
    change_mgmt_score: float = Field(..., ge=0, le=10)
    talent_score: float = Field(..., ge=0, le=10)
    process_redesign_score: float = Field(..., ge=0, le=10)
    exec_alignment_score: float = Field(..., ge=0, le=10)
    integration_depth_score: float = Field(..., ge=0, le=10)
    governance_score: float = Field(..., ge=0, le=10)
    culture_score: float = Field(..., ge=0, le=10)
    notes: Optional[str] = None


class CompanyCreate(CompanyBase):
    company_id: Optional[str] = None
    name: Optional[str] = None
    roi_pct: Optional[float] = None
    year: Optional[int] = 2024


class CompanyUpdate(BaseModel):
    industry: Optional[str] = None
    company_size: Optional[str] = None
    ai_investment_m: Optional[float] = None
    pilot_count: Optional[int] = None
    data_quality_score: Optional[float] = Field(None, ge=0, le=10)
    change_mgmt_score: Optional[float] = Field(None, ge=0, le=10)
    talent_score: Optional[float] = Field(None, ge=0, le=10)
    process_redesign_score: Optional[float] = Field(None, ge=0, le=10)
    exec_alignment_score: Optional[float] = Field(None, ge=0, le=10)
    integration_depth_score: Optional[float] = Field(None, ge=0, le=10)
    governance_score: Optional[float] = Field(None, ge=0, le=10)
    culture_score: Optional[float] = Field(None, ge=0, le=10)
    notes: Optional[str] = None


class CompanyOut(CompanyBase):
    id: int
    company_id: str
    year: int
    name: Optional[str] = None
    capability_tier: str
    roi_pct: float
    capability_composite: Optional[float] = None
    synergy_index: Optional[float] = None
    org_readiness_score: Optional[float] = None
    created_at: datetime

    model_config = {"from_attributes": True, "protected_namespaces": ()}


class CompanyListOut(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[CompanyOut]
