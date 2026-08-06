from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import engine, Base
from app.api.routes import auth, companies, simulator, analytics, ml


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all tables on startup
    Base.metadata.create_all(bind=engine)
    # Warm up predictor (loads model into memory once)
    try:
        from app.ml.pipeline.predictor import Predictor
        Predictor.get()
    except FileNotFoundError:
        print("[startup] Model not found — run `python -m app.db.seed` first.")
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Research-grade AI Adoption ROI platform. "
        "6-model competition | SHAP explainability | DoWhy causal inference | "
        "1,500 companies × 3 years | 27 engineered features."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,      prefix="/api/v1/auth",      tags=["auth"])
app.include_router(companies.router, prefix="/api/v1/companies",  tags=["companies"])
app.include_router(simulator.router, prefix="/api/v1/simulator",  tags=["simulator"])
app.include_router(analytics.router, prefix="/api/v1/analytics",  tags=["analytics"])
app.include_router(ml.router,        prefix="/api/v1/ml",         tags=["ml-lab"])


@app.get("/", tags=["health"])
def root():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@app.get("/health", tags=["health"])
def health():
    return {"status": "healthy"}
