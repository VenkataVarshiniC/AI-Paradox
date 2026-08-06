import uuid
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from app.models.company import Company
from app.schemas.company import CompanyCreate, CompanyUpdate
from app.ml.pipeline.features import engineer_features, get_tier
from app.ml.pipeline.predictor import Predictor
import pandas as pd


def _derive_tier(data: dict) -> str:
    scores = [data.get(k, 5) for k in [
        "process_redesign_score", "exec_alignment_score",
        "change_mgmt_score", "data_quality_score", "talent_score"
    ]]
    return get_tier(sum(scores) / 5)


def _compute_engineered(data: dict) -> dict:
    row = pd.DataFrame([data])
    from app.ml.pipeline.features import engineer_features
    eng = engineer_features(row)
    return {
        "capability_composite": float(eng["capability_composite"].iloc[0]) if "capability_composite" in eng.columns else None,
        "synergy_index": float(eng["synergy_index"].iloc[0]) if "synergy_index" in eng.columns else None,
        "org_readiness_score": float(eng["org_readiness_score"].iloc[0]) if "org_readiness_score" in eng.columns else None,
        "investment_efficiency": float(eng["investment_efficiency"].iloc[0]) if "investment_efficiency" in eng.columns else None,
        "pilot_fatigue_index": float(eng["pilot_fatigue_index"].iloc[0]) if "pilot_fatigue_index" in eng.columns else None,
        "capability_momentum": float(eng["capability_momentum"].iloc[0]) if "capability_momentum" in eng.columns else None,
    }


def get_company(db: Session, company_id: int) -> Optional[Company]:
    return db.query(Company).filter(Company.id == company_id).first()


def get_companies(db: Session, skip: int = 0, limit: int = 50,
                  industry: Optional[str] = None, tier: Optional[str] = None,
                  year: Optional[int] = None, min_roi: Optional[float] = None,
                  max_roi: Optional[float] = None):
    q = db.query(Company)
    if industry: q = q.filter(Company.industry == industry)
    if tier:     q = q.filter(Company.capability_tier == tier)
    if year:     q = q.filter(Company.year == year)
    if min_roi is not None: q = q.filter(Company.roi_pct >= min_roi)
    if max_roi is not None: q = q.filter(Company.roi_pct <= max_roi)
    total = q.count()
    items = q.order_by(Company.roi_pct.desc()).offset(skip).limit(limit).all()
    return total, items


def create_company(db: Session, payload: CompanyCreate) -> Company:
    data = payload.model_dump()
    if not data.get("company_id"):
        data["company_id"] = "C" + str(uuid.uuid4())[:8].upper()
    if data.get("roi_pct") is None:
        try:
            result = Predictor.get().predict(data)
            data["roi_pct"] = result["predicted_roi"]
        except Exception:
            data["roi_pct"] = 0.0
    data["capability_tier"] = _derive_tier(data)
    eng = _compute_engineered(data)
    data.update(eng)
    company = Company(**{k: v for k, v in data.items() if hasattr(Company, k)})
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


def update_company(db: Session, company_id: int, payload: CompanyUpdate) -> Optional[Company]:
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        return None
    updates = payload.model_dump(exclude_unset=True)
    for k, v in updates.items():
        setattr(company, k, v)
    full = {c.name: getattr(company, c.name) for c in Company.__table__.columns}
    company.capability_tier = _derive_tier(full)
    eng = _compute_engineered(full)
    for k, v in eng.items():
        if v is not None:
            setattr(company, k, v)
    db.commit()
    db.refresh(company)
    return company


def delete_company(db: Session, company_id: int) -> bool:
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        return False
    db.delete(company)
    db.commit()
    return True


def get_company_trajectory(db: Session, company_id: str):
    return (
        db.query(Company)
        .filter(Company.company_id == company_id)
        .order_by(Company.year)
        .all()
    )
