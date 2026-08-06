from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Text
from sqlalchemy.sql import func
from app.core.database import Base


class MLRun(Base):
    __tablename__ = "ml_runs"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String, unique=True, index=True, nullable=False)
    model_name = Column(String, nullable=False, index=True)
    status = Column(String, default="running")  # running | completed | failed

    # Hyperparameters
    params = Column(JSON, nullable=True)

    # Metrics
    r2_train = Column(Float, nullable=True)
    r2_test = Column(Float, nullable=True)
    mae_test = Column(Float, nullable=True)
    rmse_test = Column(Float, nullable=True)
    cv_r2_mean = Column(Float, nullable=True)
    cv_r2_std = Column(Float, nullable=True)
    training_time_s = Column(Float, nullable=True)

    # Artifacts
    feature_importance = Column(JSON, nullable=True)
    cv_scores = Column(JSON, nullable=True)
    residuals_summary = Column(JSON, nullable=True)

    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
