# AI Adoption Paradox — Frontend v2

React + Vite single-page scroll app. 7 sections, all wired to backend v2.

## Stack
- React 18 + Vite
- Framer Motion (scroll animations, number counters, AnimatePresence)
- Recharts (bar, line, scatter, radar, area charts)
- Axios (API client)
- Plain CSS Modules (no Tailwind)

## Setup
```bash
npm install
npm run dev
```
Runs on `http://localhost:5173`. Backend must be running on `http://localhost:8000`.
Vite proxies `/api` → `http://localhost:8000` — no CORS issues.

## Sections (scroll order)

| Section | ID | What it shows |
|---|---|---|
| **Thesis** | `#thesis` | Animated SVG paradox chart, 4 KPI counters |
| **Drivers** | `#drivers` | Feature importance bars, industry chart, interactive scatter |
| **Model Lab** | `#lab` | 6-model leaderboard, SHAP explanations, feature engineering docs |
| **Causal** | `#causal` | DoWhy ATEs, causal DAG, 3-year trends, ROI distribution |
| **Simulator** | `#simulator` | Live ROI prediction with CIs, gap analysis, benchmark bars |
| **Deep Dive** | `#deepdive` | Company selector, radar chart, trajectory, SHAP waterfall |
| **Explorer** | `#explorer` | Paginated filterable table of all companies |

## API endpoints used
```
/api/v1/analytics/overview
/api/v1/analytics/scatter
/api/v1/analytics/leaderboard
/api/v1/analytics/shap/global
/api/v1/analytics/causal/effects
/api/v1/analytics/causal/dag
/api/v1/analytics/trends/yearly
/api/v1/analytics/distribution/roi
/api/v1/ml/leaderboard
/api/v1/ml/champion/feature-importance
/api/v1/ml/shap/global
/api/v1/ml/features/engineering
/api/v1/simulator/predict
/api/v1/companies
/api/v1/companies/trajectory/{id}
```

## Design tokens (src/styles/tokens.css)
- `--void` `--void-card` — dark canvas
- `--violet` `--violet-bright` — primary accent
- `--mint` — positive ROI / success
- `--coral` — negative ROI / loss
- `--amber` — warning / mid-tier
- `--blue` — secondary accent
- `--font-display` Space Grotesk — headlines
- `--font-body` Inter — UI text
- `--font-mono` JetBrains Mono — all numbers/metrics
