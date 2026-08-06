from pydantic_settings import BaseSettings
from typing import List
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    APP_ENV: str = "development"
    APP_NAME: str = "AI Adoption Paradox API v2"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = True

    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/ai_adoption_v2"

    SECRET_KEY: str = "dev-secret-key-change-in-production-min-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    REDIS_URL: str = "redis://localhost:6379/0"
    USE_REDIS: bool = False

    MLFLOW_TRACKING_URI: str = "./mlruns"
    MLFLOW_EXPERIMENT_NAME: str = "ai-adoption-paradox"

    MODEL_DIR: str = "app/ml/models"
    N_COMPANIES: int = 1500
    RANDOM_SEED: int = 42

    model_config = {"protected_namespaces": (), "env_file": str(BASE_DIR / ".env"), "env_file_encoding": "utf-8"}


settings = Settings()

if settings.DEBUG:
    print(f"[config] ENV={settings.APP_ENV} | DB={settings.DATABASE_URL[:40]}...")
