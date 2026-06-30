# AI Adoption Paradox — Backend

FastAPI + PostgreSQL + scikit-learn backend for the Enterprise AI Adoption ROI platform.

## Stack
- FastAPI (REST API)
- PostgreSQL + SQLAlchemy 2.0 + Alembic (migrations)
- scikit-learn GradientBoostingRegressor (ROI prediction model, pre-trained, R²=0.91)
- JWT auth (python-jose + passlib/bcrypt)
- pytest (test suite, SQLite in-memory for tests)

## Project structure
```
backend/
├── app/
│   ├── api/routes/       # auth, companies, simulator, analytics
│   ├── core/             # config, database, security
│   ├── db/                # seed script
│   ├── ml/                # model_service.py + trained model artifacts
│   ├── models/            # SQLAlchemy ORM models
│   ├── schemas/           # Pydantic request/response schemas
│   └── services/          # business logic layer
├── alembic/               # DB migrations
├── tests/                 # pytest suite
├── main.py                # FastAPI app entrypoint
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

## Quick start (Docker — recommended)
```bash
cp .env.example .env
docker compose up --build
```
This starts Postgres, seeds 500 synthetic companies, trains/loads the ML model, and runs the API on `http://localhost:8000`.

## Quick start (local, no Docker)
```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env -> point DATABASE_URL at your local Postgres

# create tables + seed 500 companies + train model
python -m app.db.seed

# run dev server
uvicorn main:app --reload
```

API docs (Swagger): `http://localhost:8000/docs`

## Environment variables (.env)
| Var | Description |
|---|---|
| `DATABASE_URL` | Postgres connection string |
| `SECRET_KEY` | JWT signing secret (32+ chars) |
| `ALLOWED_ORIGINS` | JSON list of allowed frontend origins |
| `MODEL_PATH` / `SCALER_PATH` | Paths to trained ML artifacts (pre-trained, included) |

## Key endpoints
| Method | Path | Description |
|---|---|---|
| POST | `/api/v1/auth/signup` | Create user, returns JWT |
| POST | `/api/v1/auth/login` | Login, returns JWT |
| GET | `/api/v1/auth/me` | Current user (requires Bearer token) |
| GET | `/api/v1/companies` | List companies (filters: industry, tier, roi range; paginated) |
| POST | `/api/v1/companies` | Create company (auto-predicts ROI if not given) |
| PATCH | `/api/v1/companies/{id}` | Update company |
| DELETE | `/api/v1/companies/{id}` | Delete company |
| POST | `/api/v1/simulator/predict` | Run "what-if" ROI simulation from capability scores |
| GET | `/api/v1/simulator/history` | Past simulations for a session |
| GET | `/api/v1/analytics/overview` | Dashboard stats: tier/industry breakdowns, feature importance |
| GET | `/api/v1/analytics/scatter?x_axis=...` | Scatter plot data for any feature vs ROI |

## The ML model
`app/ml/model_service.py` trains a `GradientBoostingRegressor` on a calibrated synthetic dataset (500 companies, grounded in MIT NANDA / McKinsey 2025 benchmarks: ~6% high performers, 95% pilot failure rate context). Achieves R²≈0.91 on held-out test data.

Pre-trained artifacts ship in `app/ml/models/` so the API works immediately. To retrain:
```bash
python -m app.ml.model_service train
```

Key insight baked into the model: **process redesign quality** and **executive alignment** together explain ~58% of ROI variance — investment dollar amount explains <1%. This is the "paradox" the whole project demonstrates.

## Running tests
```bash
pip install pytest pytest-asyncio
pytest -v
```
Tests use an isolated SQLite DB (no Postgres needed) and cover health, auth, company CRUD, simulator predictions, and analytics aggregation.

## Database seed
`python -m app.db.seed` generates 500 synthetic companies across 8 industries with realistic capability-score distributions and inserts them into Postgres. Re-run with `--force` to wipe and reseed.
