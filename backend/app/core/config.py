from pydantic_settings import BaseSettings
from typing import List
import json


class Settings(BaseSettings):
    APP_ENV: str = "development"
    APP_NAME: str = "AI Adoption Paradox API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/ai_adoption_db"

    SECRET_KEY: str = "dev-secret-key-change-in-production-min-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    MODEL_PATH: str = "app/ml/models/roi_model.joblib"
    SCALER_PATH: str = "app/ml/models/scaler.joblib"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    # Parse ALLOWED_ORIGINS if it's a JSON string
    @classmethod
    def parse_origins(cls, v):
        if isinstance(v, str):
            return json.loads(v)
        return v


settings = Settings()
