from pydantic import BaseModel
from typing import List, Optional, Dict

class TierStat(BaseModel):
    capability_tier: str
    count: int
    avg_roi: float
    avg_investment: float
    avg_pilots: float
    pct_of_total: float
    avg_composite: Optional[float] = None

class IndustryStat(BaseModel):
    industry: str
    count: int
    avg_roi: float
    avg_investment: float
    high_performer_pct: float
    avg_composite: Optional[float] = None

class FeatureImportance(BaseModel):
    feature: str
    label: str
    importance: float
    mean_abs_shap: Optional[float] = None

class OverviewStats(BaseModel):
    total_companies: int
    high_performer_pct: float
    avg_roi: float
    median_roi: float
    negative_roi_pct: float
    tier_stats: List[TierStat]
    industry_stats: List[IndustryStat]
    feature_importance: List[FeatureImportance]
    shap_available: bool = False
    model_config = {"protected_namespaces": ()}

class ModelRunOut(BaseModel):
    rank: int
    model_name: str
    cv_r2_mean: Optional[float]
    cv_r2_std: Optional[float]
    r2_test: Optional[float]
    mae_test: Optional[float]
    rmse_test: Optional[float]
    training_time_s: Optional[float]
    overfitting_gap: Optional[float]
    relative_improvement_vs_baseline: Optional[float]
    is_champion: bool
    status: str

class LeaderboardOut(BaseModel):
    models: List[ModelRunOut]
    champion: Optional[ModelRunOut]
    model_config = {"protected_namespaces": ()}

class ScatterPoint(BaseModel):
    company_id: str
    industry: str
    x: float
    y: float
    tier: str
    roi_pct: float

class ScatterData(BaseModel):
    x_axis: str
    y_axis: str = "roi_pct"
    points: List[ScatterPoint]

class CausalEffect(BaseModel):
    treatment: str
    delta: float
    ate: float
    ci_lower_95: float
    ci_upper_95: float
    method: str
    interpretation: str

class TrajectoryPoint(BaseModel):
    year: int
    roi_pct: float
    capability_composite: Optional[float]
    capability_tier: str

class CompanyTrajectory(BaseModel):
    company_id: str
    industry: str
    trajectory: List[TrajectoryPoint]
