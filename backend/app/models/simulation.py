from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from app.core.database import Base


class SimulationResult(Base):
    __tablename__ = "simulation_results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    session_id = Column(String, nullable=True)  # for anonymous users

    # Input scores
    process_redesign_score = Column(Float, nullable=False)
    exec_alignment_score = Column(Float, nullable=False)
    change_mgmt_score = Column(Float, nullable=False)
    data_quality_score = Column(Float, nullable=False)
    talent_score = Column(Float, nullable=False)
    governance_score = Column(Float, nullable=False)
    culture_score = Column(Float, nullable=False)
    integration_depth_score = Column(Float, nullable=False)
    ai_investment_m = Column(Float, nullable=False)
    pilot_count = Column(Integer, nullable=False)

    # Output
    predicted_roi = Column(Float, nullable=False)
    predicted_tier = Column(String, nullable=False)
    gap_analysis = Column(JSON, nullable=True)  # top improvement levers

    created_at = Column(DateTime(timezone=True), server_default=func.now())
