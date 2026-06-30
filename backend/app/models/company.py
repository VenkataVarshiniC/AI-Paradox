from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from app.core.database import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=True)
    industry = Column(String, nullable=False, index=True)
    company_size = Column(String, nullable=False)

    # Investment
    ai_investment_m = Column(Float, nullable=False)
    pilot_count = Column(Integer, nullable=False)

    # Capability scores (0-10)
    data_quality_score = Column(Float, nullable=False)
    change_mgmt_score = Column(Float, nullable=False)
    talent_score = Column(Float, nullable=False)
    process_redesign_score = Column(Float, nullable=False)
    exec_alignment_score = Column(Float, nullable=False)
    integration_depth_score = Column(Float, nullable=False)
    governance_score = Column(Float, nullable=False)
    culture_score = Column(Float, nullable=False)

    # Derived
    capability_tier = Column(String, nullable=False, index=True)
    roi_pct = Column(Float, nullable=False)

    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
