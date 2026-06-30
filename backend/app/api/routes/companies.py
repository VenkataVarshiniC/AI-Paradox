from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.schemas.company import CompanyCreate, CompanyUpdate, CompanyOut, CompanyListOut
from app.services import company_service

router = APIRouter()


@router.get("", response_model=CompanyListOut)
def list_companies(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    industry: Optional[str] = None,
    tier: Optional[str] = Query(None, alias="tier"),
    min_roi: Optional[float] = None,
    max_roi: Optional[float] = None,
    db: Session = Depends(get_db),
):
    skip = (page - 1) * page_size
    total, items = company_service.get_companies(
        db, skip=skip, limit=page_size,
        industry=industry, tier=tier, min_roi=min_roi, max_roi=max_roi,
    )
    return {"total": total, "page": page, "page_size": page_size, "items": items}


@router.get("/{company_id}", response_model=CompanyOut)
def get_company(company_id: int, db: Session = Depends(get_db)):
    company = company_service.get_company(db, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


@router.post("", response_model=CompanyOut, status_code=201)
def create_company(payload: CompanyCreate, db: Session = Depends(get_db)):
    return company_service.create_company(db, payload)


@router.patch("/{company_id}", response_model=CompanyOut)
def update_company(company_id: int, payload: CompanyUpdate, db: Session = Depends(get_db)):
    company = company_service.update_company(db, company_id, payload)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


@router.delete("/{company_id}", status_code=204)
def delete_company(company_id: int, db: Session = Depends(get_db)):
    ok = company_service.delete_company(db, company_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Company not found")
