# The AI Adoption Paradox

> **Why enterprises invest billions in AI and most fail to achieve ROI — a data-driven framework for transformation success**

A research-grade, full-stack analytics platform that quantifies the organizational drivers of enterprise AI return on investment across 1,500 companies, 12 industries, and 3 years. Built to demonstrate that investment size explains less than 1% of AI ROI variance — while process redesign and executive alignment explain 58%.

[![Backend](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square)](https://fastapi.tiangolo.com)
[![ML](https://img.shields.io/badge/ML-scikit--learn%20%7C%20XGBoost%20%7C%20LightGBM-F7931E?style=flat-square)](https://scikit-learn.org)
[![Frontend](https://img.shields.io/badge/Frontend-React%2018%20%2B%20Vite-61DAFB?style=flat-square)](https://react.dev)
[![Database](https://img.shields.io/badge/Database-PostgreSQL-4169E1?style=flat-square)](https://postgresql.org)

---

## The Core Finding

| What executives think drives AI ROI | What the data actually shows |
|---|---|
| Investment size | < 1% of ROI variance |
| Number of pilots | Negative above 8 pilots |
| **Process redesign quality** | **29.2% of ROI variance** |
| **Executive alignment** | **28.9% of ROI variance** |
| Change management | 14.2% |
| Data quality | 13.0% |

On a synthetic dataset of 1,500 companies, the champion model (RandomForest) reaches a test R² of 0.886. SHAP values explain every individual prediction. DoWhy backdoor adjustment estimates that raising process redesign by 1 point increases ROI by 8.67%, an estimate that holds only under the assumed causal graph and on synthetic data.

---

## What's Inside

```
ai-adoption-paradox/
├── backend/          # FastAPI + PostgreSQL + ML pipeline
└── frontend/         # React + Vite + Framer Motion
```

---

## Architecture

```
Browser (React 18 + Framer Motion + Recharts)
    │
    │  HTTP/JSON — Vite proxy (:5173 → :8000)
    ▼
FastAPI Server (:8000)
    ├── /api/v1/auth          JWT authentication
    ├── /api/v1/companies     CRUD + 3-year trajectory
    ├── /api/v1/simulator     Live ROI prediction + SHAP + causal
    ├── /api/v1/analytics     Overview + scatter + leaderboard + trends
    └── /api/v1/ml            Model lab + SHAP + causal + feature docs
         │
         ├── PostgreSQL (:5432)
         │    ├── companies          4,500 rows (1,500 × 3 years)
         │    ├── ml_runs            6 model competition results
         │    ├── simulation_results Every simulator prediction saved
         │    └── users              Auth table
         │
         └── ML Artifacts (backend/app/ml/models/)
              ├── champion_model.joblib      Trained RandomForest
              ├── champion_meta.joblib       R², MAE, feature importances, CI metadata
              ├── leaderboard.joblib         All 6 model results
              ├── shap_global.joblib         Cached global SHAP values
              ├── causal_results.joblib      Cached DoWhy ATEs
              └── X_train_sample.joblib      Background data for local SHAP
```

---

## Quick Start

### Prerequisites
- Python 3.12
- Node.js 18+
- PostgreSQL 14+

### 1. Backend setup

```bash
cd backend

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Create database (PostgreSQL must be running)
psql -U postgres -c "CREATE DATABASE ai_adoption_v2;"

# Configure environment
cp .env.example .env
# Open .env and set DATABASE_URL with your postgres password:
# DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/ai_adoption_v2

# Run full pipeline — generates data, trains 6 models, seeds DB (~3-5 mins)
python -m app.db.seed

# Start API
uvicorn main:app --reload
```

API runs at `http://localhost:8000`
Swagger UI at `http://localhost:8000/docs`
Demo credentials: `admin@paradox.ai` / `demo1234`

### 2. Frontend setup

Open a second terminal:

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend runs at `http://localhost:5173`
Vite automatically proxies `/api` requests to `http://localhost:8000` — no CORS configuration needed.

---

## The ML Pipeline

Running `python -m app.db.seed` executes 9 steps in sequence:

| Step | What happens |
|---|---|
| 1 | Create PostgreSQL tables via SQLAlchemy |
| 2 | Generate 4,500-row synthetic dataset (1,500 companies × 3 years, 12 industries) |
| 3 | Engineer 27 features from 10 raw inputs |
| 4 | Run 6-model competition with 5-fold cross-validation |
| 5 | Persist leaderboard to DB and disk |
| 6 | Compute SHAP global explanations (TreeExplainer) |
| 7 | Estimate causal ATEs with DoWhy backdoor adjustment |
| 8 | Bulk-insert 4,500 company rows into PostgreSQL |
| 9 | Create demo admin user |

Re-run with `--force` to wipe and reseed everything.

### Model competition results (typical run)

| Rank | Model | CV R² | Test R² | MAE |
|---|---|---|---|---|
| 🏆 1 | RandomForest | 0.874 ± 0.014 | 0.886 | 10.7% |
| 2 | GradientBoosting | 0.871 ± 0.014 | 0.885 | 10.5% |
| 3 | LinearRegression | 0.870 ± 0.023 | 0.883 | 10.7% |
| 4 | Ridge | 0.870 ± 0.024 | 0.883 | 10.7% |
| 5 | XGBoost | 0.868 ± 0.013 | 0.877 | 10.6% |
| 6 | LightGBM | 0.865 ± 0.013 | 0.875 | 10.8% |

### Feature engineering (27 features from 10 raw inputs)

```
Raw (10)        process_redesign, exec_alignment, change_mgmt, data_quality,
                talent, governance, culture, integration_depth, investment, pilots

Composite (4)   capability_composite, org_readiness_score (causal-weighted),
                synergy_index (process × exec), top2_synergy

Investment (4)  investment_efficiency, pilot_fatigue_index,
                investment_per_pilot, log_investment

Threshold (5)   capability_above_threshold, weak_link_score,
                strong_link_score, capability_variance, capability_momentum

Non-linear (4)  process_sq, exec_sqrt, data_talent_product, change_exec_ratio
```

---

## The Frontend — 7 Sections

The frontend is a single-page scroll application. No tab navigation — the user scrolls through a continuous narrative from thesis to evidence to tool to data.

| Section | ID | What it shows |
|---|---|---|
| **Thesis** | `#thesis` | Animated SVG paradox chart, 4 KPI counters that count up on scroll |
| **Drivers** | `#drivers` | Feature importance bars, industry chart, interactive 5-axis scatter plot |
| **Model Lab** | `#lab` | 6-model leaderboard, SHAP explanations, feature engineering documentation |
| **Causal** | `#causal` | DoWhy ATEs with CIs, causal DAG, 3-year trends, ROI distribution histogram |
| **Simulator** | `#simulator` | Live ROI prediction with sliders, confidence intervals, gap analysis |
| **Deep Dive** | `#deepdive` | Company selector, radar chart, 3-year trajectory, SHAP waterfall |
| **Explorer** | `#explorer` | Paginated filterable table of all 1,500 companies |

---

## The Capability Tiers

Companies are classified into four tiers based on the average of their five core capability scores:

| Tier | Composite score | Avg ROI | % of market | What it means |
|---|---|---|---|---|
| **Lagging** | < 3.2 | −21% | 15% | AI bolted onto unchanged processes |
| **Experimenting** | 3.2 – 5.0 | +22% | 68% | Scattered pilots, no scaling discipline |
| **Scaling** | 5.0 – 6.8 | +82% | 11% | Systematic process redesign underway |
| **High Performer** | > 6.8 | +123% | 6% | AI embedded in organizational DNA |

Thresholds calibrated to match McKinsey 2025 State of AI high-performer benchmark (6%).

---

## The Simulator — How Live Prediction Works

When a slider moves, the following happens in under 100ms:

1. **Debounce** — waits 200ms after the last slider movement before firing
2. **Feature engineering** — 10 raw inputs → 27 features, same pipeline as training
3. **Model inference** — 300 Random Forest trees vote, average = predicted ROI
4. **Confidence intervals** — 80% (±1.282σ) and 95% (±1.96σ) from bootstrap residual std
5. **Tier assignment** — composite score threshold lookup
6. **Gap analysis** — distance to 9.0 × feature importance = ranked ROI uplift opportunities
7. **Peer + benchmark comparison** — SQL aggregations against DB in real time
8. **SHAP local** (optional, `include_shap: true`) — TreeExplainer waterfall per company
9. **Causal counterfactual** (optional, `include_causal: true`) — DoWhy next-tier analysis

---

## Key API Endpoints

### Simulator
```
POST /api/v1/simulator/predict     Live ROI prediction + CI + tier + gap analysis
GET  /api/v1/simulator/history     Past simulation records
```

### Analytics
```
GET /api/v1/analytics/overview            Portfolio stats + feature importance
GET /api/v1/analytics/scatter?x_axis=...  Any feature vs ROI scatter data
GET /api/v1/analytics/leaderboard         6-model competition results
GET /api/v1/analytics/shap/global         SHAP global importance values
GET /api/v1/analytics/causal/effects      DoWhy ATE estimates
GET /api/v1/analytics/causal/dag          Causal DAG nodes and edges
GET /api/v1/analytics/trends/yearly       Year-over-year trends 2022–2024
GET /api/v1/analytics/distribution/roi    ROI histogram data
```

### ML Lab
```
GET  /api/v1/ml/leaderboard               Full model comparison table
GET  /api/v1/ml/champion/meta             Champion model metadata
GET  /api/v1/ml/champion/feature-importance  Ranked feature importances
GET  /api/v1/ml/shap/global               SHAP global values
GET  /api/v1/ml/causal/effects            Causal ATEs
GET  /api/v1/ml/features/engineering      Feature engineering documentation
POST /api/v1/ml/retrain                   Trigger background retrain
```

### Companies
```
GET    /api/v1/companies                    List with filters (tier, industry, year, ROI range)
GET    /api/v1/companies/{id}               Single company
GET    /api/v1/companies/trajectory/{cid}   3-year capability trajectory
POST   /api/v1/companies                    Create (auto-predicts ROI)
PATCH  /api/v1/companies/{id}               Update
DELETE /api/v1/companies/{id}               Delete
```

---

## Tech Stack

### Backend
| Layer | Technology |
|---|---|
| API framework | FastAPI 0.111 |
| Database | PostgreSQL + SQLAlchemy 2.0 + Alembic |
| Core ML | scikit-learn 1.4.2 |
| Boosting | XGBoost 2.0.3 + LightGBM 4.3.0 |
| Explainability | SHAP 0.45.1 |
| Causal inference | DoWhy 0.12 |
| HPO | Optuna 3.6.1 |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| Testing | pytest + SQLite in-memory |

### Frontend
| Layer | Technology |
|---|---|
| Framework | React 18 + Vite |
| Animation | Framer Motion 11 |
| Charts | Recharts |
| HTTP client | Axios |
| Styling | Plain CSS Modules |
| Fonts | Space Grotesk + Inter + JetBrains Mono |

---

## Running Tests

```bash
cd backend
pytest -v
```

Test suite uses SQLite in-memory — no PostgreSQL required. Covers health, auth, company CRUD, simulator validation, feature engineering unit tests, and data generator tests.

---

## Data Sources & Calibration

The dataset is synthetic but calibrated to match findings from:

- **McKinsey State of AI 2025** — 6% high-performer rate, average ROI gap
- **MIT NANDA 2024** — 95% pilot failure statistic, process redesign as top predictor
- **Gartner AI Adoption Survey 2024** — data quality as barrier for 67% of firms
- **BCG AI at Scale 2024** — executive alignment requirement for scaling
- **Stanford AI Index 2025** — industry-specific adoption variance

---

## Environment Variables

Copy `.env.example` to `.env` in the backend folder and set:

| Variable | Description | Required |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | ✅ |
| `SECRET_KEY` | JWT signing secret (32+ chars) | ✅ |
| `ALLOWED_ORIGINS` | Frontend URL(s) for CORS | ✅ |
| `USE_REDIS` | Enable Redis caching for SHAP | Optional |
| `REDIS_URL` | Redis connection string | If USE_REDIS=True |
| `MLFLOW_TRACKING_URI` | MLflow experiment directory | Optional |

---

## Methodological Transparency

The dataset is synthetic and calibrated — not collected from real companies. The causal DAG encodes domain knowledge assumptions that would require validation with real-world natural experiments or instrumental variables in a production context. Prediction intervals are derived from residual standard deviation and are indicative rather than statistically guaranteed coverage intervals. The model rediscovering approximately the same feature weights encoded in data generation is a deliberate validation check, not evidence of independent discovery.

---

## Project Structure

```
backend/
├── app/
│   ├── api/routes/         auth · companies · simulator · analytics · ml
│   ├── core/               config · database · security
│   ├── db/                 seed.py — full pipeline orchestrator
│   ├── ml/
│   │   ├── pipeline/       features.py · data_generator.py · model_registry.py · predictor.py
│   │   ├── explainability/ shap_engine.py
│   │   ├── causal/         causal_engine.py
│   │   └── evaluation/     model_evaluator.py
│   ├── models/             SQLAlchemy ORM — company · user · simulation · ml_run
│   ├── schemas/            Pydantic — company · simulator · analytics · user
│   └── services/           company · simulator · analytics · auth
├── alembic/                DB migrations
├── tests/                  health · auth · companies · simulator · features · data_generator
├── main.py
└── requirements.txt

frontend/
├── src/
│   ├── api/client.js       Axios — all endpoint calls
│   ├── components/         Nav · Footer · ParadoxHero · AnimatedNumber · Reveal · States
│   ├── hooks/useFetch.js   Data fetching with loading/error/reload
│   ├── sections/           ThesisSection · DriversSection · ModelLabSection ·
│   │                       CausalSection · SimulatorSection · DeepDiveSection · ExplorerSection
│   └── styles/tokens.css   Design tokens — color · type · spacing
├── index.html
├── vite.config.js
└── package.json