from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Index
from sqlalchemy.sql import func
from app.core.database import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(String, index=True, nullable=False)
    year = Column(Integer, nullable=False, default=2024)

    # Identity
    name = Column(String, nullable=True)
    industry = Column(String, nullable=False, index=True)
    company_size = Column(String, nullable=False)
    region = Column(String, nullable=True)

    # Investment
    ai_investment_m = Column(Float, nullable=False)
    pilot_count = Column(Integer, nullable=False)
    years_ai_investment = Column(Integer, nullable=True, default=1)

    # Raw capability scores (0-10)
    data_quality_score = Column(Float, nullable=False)
    change_mgmt_score = Column(Float, nullable=False)
    talent_score = Column(Float, nullable=False)
    process_redesign_score = Column(Float, nullable=False)
    exec_alignment_score = Column(Float, nullable=False)
    integration_depth_score = Column(Float, nullable=False)
    governance_score = Column(Float, nullable=False)
    culture_score = Column(Float, nullable=False)

    # Engineered features (computed at seed time)
    capability_composite = Column(Float, nullable=True)
    synergy_index = Column(Float, nullable=True)
    org_readiness_score = Column(Float, nullable=True)
    investment_efficiency = Column(Float, nullable=True)
    pilot_fatigue_index = Column(Float, nullable=True)
    capability_momentum = Column(Float, nullable=True)

    # Outcomes
    capability_tier = Column(String, nullable=False, index=True)
    roi_pct = Column(Float, nullable=False)
    roi_year_2 = Column(Float, nullable=True)
    roi_year_3 = Column(Float, nullable=True)

    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("ix_company_tier_roi", "capability_tier", "roi_pct"),
        Index("ix_company_industry_year", "industry", "year"),
        Index("ix_company_id_year", "company_id", "year", unique=True),
    )
