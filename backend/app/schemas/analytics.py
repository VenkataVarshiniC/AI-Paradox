from pydantic import BaseModel
from typing import List, Optional


class TierStat(BaseModel):
    capability_tier: str
    count: int
    avg_roi: float
    avg_investment: float
    avg_pilots: float
    pct_of_total: float


class IndustryStat(BaseModel):
    industry: str
    count: int
    avg_roi: float
    avg_investment: float
    high_performer_pct: float


class FeatureImportance(BaseModel):
    feature: str
    label: str
    importance: float


class OverviewStats(BaseModel):
    total_companies: int
    high_performer_pct: float
    avg_roi: float
    median_roi: float
    negative_roi_pct: float
    model_r2: float
    model_mae: float
    tier_stats: List[TierStat]
    industry_stats: List[IndustryStat]
    feature_importance: List[FeatureImportance]


class ScatterPoint(BaseModel):
    company_id: str
    industry: str
    x: float
    y: float
    tier: str
    roi_pct: float


class ScatterData(BaseModel):
    x_axis: str
    y_axis: str
    points: List[ScatterPoint]
