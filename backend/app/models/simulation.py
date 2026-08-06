from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from app.core.database import Base


class SimulationResult(Base):
    __tablename__ = "simulation_results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    session_id = Column(String, nullable=True)

    # Inputs
    process_redesign_score = Column(Float)
    exec_alignment_score = Column(Float)
    change_mgmt_score = Column(Float)
    data_quality_score = Column(Float)
    talent_score = Column(Float)
    governance_score = Column(Float)
    culture_score = Column(Float)
    integration_depth_score = Column(Float)
    ai_investment_m = Column(Float)
    pilot_count = Column(Integer)

    # Engineered features at time of prediction
    engineered_features = Column(JSON, nullable=True)

    # Outputs
    predicted_roi = Column(Float)
    roi_lower_80 = Column(Float, nullable=True)
    roi_upper_80 = Column(Float, nullable=True)
    roi_lower_95 = Column(Float, nullable=True)
    roi_upper_95 = Column(Float, nullable=True)
    predicted_tier = Column(String)
    model_used = Column(String, nullable=True)

    # SHAP + gap
    shap_values = Column(JSON, nullable=True)
    gap_analysis = Column(JSON, nullable=True)
    causal_effects = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
