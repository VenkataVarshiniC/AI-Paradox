from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
import uuid

from app.models.company import Company
from app.schemas.company import CompanyCreate, CompanyUpdate
from app.ml.model_service import ROIPredictor, get_tier


def _derive_tier(data: dict) -> str:
    scores = [
        data.get("process_redesign_score", 5),
        data.get("exec_alignment_score", 5),
        data.get("change_mgmt_score", 5),
        data.get("data_quality_score", 5),
        data.get("talent_score", 5),
    ]
    return get_tier(sum(scores) / 5)


def get_company(db: Session, company_id: int) -> Optional[Company]:
    return db.query(Company).filter(Company.id == company_id).first()


def get_company_by_code(db: Session, code: str) -> Optional[Company]:
    return db.query(Company).filter(Company.company_id == code).first()


def get_companies(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    industry: Optional[str] = None,
    tier: Optional[str] = None,
    min_roi: Optional[float] = None,
    max_roi: Optional[float] = None,
):
    q = db.query(Company)
    if industry:
        q = q.filter(Company.industry == industry)
    if tier:
        q = q.filter(Company.capability_tier == tier)
    if min_roi is not None:
        q = q.filter(Company.roi_pct >= min_roi)
    if max_roi is not None:
        q = q.filter(Company.roi_pct <= max_roi)
    total = q.count()
    items = q.order_by(Company.roi_pct.desc()).offset(skip).limit(limit).all()
    return total, items


def create_company(db: Session, payload: CompanyCreate) -> Company:
    data = payload.model_dump()
    if not data.get("company_id"):
        data["company_id"] = "C" + str(uuid.uuid4())[:8].upper()

    # Predict ROI if not provided
    if data.get("roi_pct") is None:
        predictor = ROIPredictor.get()
        result = predictor.predict(data)
        data["roi_pct"] = result["predicted_roi"]

    data["capability_tier"] = _derive_tier(data)

    company = Company(**data)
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
    # Re-derive tier
    company.capability_tier = _derive_tier({
        "process_redesign_score": company.process_redesign_score,
        "exec_alignment_score": company.exec_alignment_score,
        "change_mgmt_score": company.change_mgmt_score,
        "data_quality_score": company.data_quality_score,
        "talent_score": company.talent_score,
    })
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
