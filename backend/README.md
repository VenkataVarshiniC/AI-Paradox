# AI Adoption Paradox — Backend v2

Research-grade ML platform for enterprise AI ROI analysis.

## What makes this research-grade

| Feature | Detail |
|---|---|
| **6-model competition** | Linear, Ridge, Random Forest, Gradient Boosting, XGBoost, LightGBM — 5-fold CV leaderboard |
| **SHAP explainability** | Global importance + per-company waterfall explanations |
| **Causal inference** | DoWhy ATE estimation with backdoor adjustment and DAG |
| **27 engineered features** | Synergy index, pilot fatigue, bottleneck score, causal-weighted composite |
| **1,500 × 3 years** | 4,500 rows, 12 industries, temporal drift, calibrated to MIT/McKinsey benchmarks |
| **Confidence intervals** | 80% + 95% prediction intervals on every simulator output |
| **MLflow tracking** | Every training run logged with params, metrics, artifacts |

## Stack

- **FastAPI** — async REST API
- **PostgreSQL** + SQLAlchemy 2.0 + Alembic — ORM + migrations
- **scikit-learn** — core ML, pipelines, cross-validation
- **XGBoost** + **LightGBM** — production-grade boosting models
- **SHAP** — ML explainability
- **DoWhy** — causal inference (Microsoft Research)
- **Optuna** — hyperparameter optimization (wired in, use via `/ml/retrain`)
- **MLflow** — experiment tracking
- **JWT + bcrypt** — auth

## Quick start

### Local (no Docker)
```bash
# 1. Create DB
psql -U postgres -c "CREATE DATABASE ai_adoption_v2;"

# 2. Install deps
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac/Linux
pip install -r requirements.txt

# 3. Configure
cp .env.example .env
# Edit .env → set DATABASE_URL with your postgres password

# 4. Run full pipeline (generates data, trains 6 models, seeds DB)
python -m app.db.seed

# 5. Start API
uvicorn main:app --reload
```

### Docker
```bash
cp .env.example .env
docker compose up --build
```

API: `http://localhost:8000`
Swagger: `http://localhost:8000/docs`
Demo login: `admin@paradox.ai` / `demo1234`

## Seed pipeline steps

`python -m app.db.seed` runs 9 steps:
1. Create DB tables
2. Generate 4,500-row synthetic dataset (1,500 companies × 3 years)
3. Engineer 27 features (17 derived from 10 raw inputs)
4. Run 6-model competition with 5-fold CV
5. Persist leaderboard to DB + disk
6. Compute SHAP global explanations (TreeExplainer / LinearExplainer)
7. Estimate causal ATEs with DoWhy backdoor adjustment
8. Bulk-insert companies into PostgreSQL
9. Create demo admin user

Re-run with `--force` to wipe and reseed.

## Key API endpoints

### Analytics
| Endpoint | Description |
|---|---|
| `GET /api/v1/analytics/overview` | Portfolio stats, tier breakdown, feature importance |
| `GET /api/v1/analytics/scatter?x_axis=...` | Scatter plot data for any feature vs ROI |
| `GET /api/v1/analytics/leaderboard` | Model competition results |
| `GET /api/v1/analytics/shap/global` | SHAP global importance + beeswarm data |
| `GET /api/v1/analytics/causal/effects` | DoWhy ATE results |
| `GET /api/v1/analytics/causal/dag` | Causal DAG nodes + edges for visualization |
| `GET /api/v1/analytics/trends/yearly` | Year-over-year capability + ROI trends |
| `GET /api/v1/analytics/distribution/roi` | ROI histogram data |

### Simulator
| Endpoint | Description |
|---|---|
| `POST /api/v1/simulator/predict` | Predict ROI + CI + tier + SHAP + causal CF |
| `GET /api/v1/simulator/history` | Past simulations |

### ML Lab
| Endpoint | Description |
|---|---|
| `GET /api/v1/ml/leaderboard` | Full model comparison table |
| `GET /api/v1/ml/champion/meta` | Champion model metadata |
| `GET /api/v1/ml/champion/feature-importance` | Ranked feature importances |
| `GET /api/v1/ml/shap/global` | SHAP global values |
| `GET /api/v1/ml/causal/effects` | Causal ATEs |
| `GET /api/v1/ml/features/engineering` | Feature engineering documentation |
| `POST /api/v1/ml/retrain` | Trigger background retrain |

### Companies
| Endpoint | Description |
|---|---|
| `GET /api/v1/companies` | List (filters: industry, tier, year, roi range) |
| `GET /api/v1/companies/{id}` | Single company |
| `GET /api/v1/companies/trajectory/{company_id}` | 3-year capability trajectory |
| `POST /api/v1/companies` | Create (auto-predicts ROI) |
| `PATCH /api/v1/companies/{id}` | Update |
| `DELETE /api/v1/companies/{id}` | Delete |

## Simulator request with SHAP + causal
```json
POST /api/v1/simulator/predict
{
  "process_redesign_score": 7.5,
  "exec_alignment_score": 7.0,
  "change_mgmt_score": 6.0,
  "data_quality_score": 6.5,
  "talent_score": 6.0,
  "governance_score": 5.5,
  "culture_score": 5.5,
  "integration_depth_score": 5.0,
  "ai_investment_m": 8.0,
  "pilot_count": 6,
  "include_shap": true,
  "include_causal": true
}
```

Returns: point prediction, 80%/95% CIs, tier, SHAP waterfall, gap analysis, causal counterfactual, peer comparison, benchmark.

## Running tests
```bash
pytest -v
```
Tests use SQLite in-memory — no Postgres required for test suite.

## Feature engineering reference

```
Raw (10):     process_redesign, exec_alignment, change_mgmt, data_quality,
              talent, governance, culture, integration_depth, investment, pilots

Composite (4): capability_composite, org_readiness_score (causal-weighted),
               synergy_index (process×exec), top2_synergy

Investment (4): investment_efficiency, pilot_fatigue_index,
                investment_per_pilot, log_investment

Threshold (5): capability_above_threshold, weak_link_score,
               strong_link_score, capability_variance, capability_momentum

Non-linear (4): process_sq, exec_sqrt, data_talent_product, change_exec_ratio
```

Total: **27 features** fed to the model (tier_numeric excluded from training).
