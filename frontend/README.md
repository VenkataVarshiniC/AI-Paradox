# AI Adoption Paradox — Frontend

React + Vite, plain CSS modules, no Tailwind. Talks to the FastAPI backend on `localhost:8000` via a dev proxy.

## Stack
- React 18 + Vite
- React Router (4 pages)
- Recharts (industry bar chart, ROI scatter plots)
- Axios (API client)
- Plain CSS Modules — no CSS framework

## Setup
```bash
npm install
npm run dev
```
Runs on `http://localhost:5173`. Requires the backend running on `http://localhost:8000` (Vite proxies `/api` → `http://localhost:8000` automatically — see `vite.config.js`).

## Pages
| Route | Page | What it shows |
|---|---|---|
| `/` | Overview | The signature "Paradox Bar," portfolio KPIs, tier distribution, ROI by industry |
| `/drivers` | ROI Drivers | Feature importance ranking + interactive scatter plots |
| `/simulator` | Simulator | Live what-if ROI prediction via sliders, calls `/simulator/predict` on every change |
| `/explorer` | Company Explorer | Paginated, filterable table of all 500 companies |

## Structure
```
src/
├── api/client.js          # axios instance + all API calls
├── components/            # reusable UI (Shell, Panel, StatCard, ParadoxBar, charts...)
├── hooks/useFetch.js       # data-fetching hook (loading/error/reload)
├── pages/                  # one file per route
├── styles/tokens.css       # design tokens: color, type, spacing
├── App.jsx                 # route definitions
└── main.jsx                 # entry point
```

## Design system
Design tokens live in `src/styles/tokens.css` as CSS custom properties:
- `--ink` / `--paper` — near-black / cream base palette
- `--violet` — single accent color, reserved for the core "paradox" insight
- `--signal-pos` / `--signal-neg` — green/red for ROI direction
- `--font-display` (Fraunces, serif) for headlines and big numbers, `--font-body` (Inter) for UI text, `--font-mono` (JetBrains Mono) for all data figures/scores/IDs

Every page uses CSS Modules (`*.module.css`) scoped per component — no global class collisions.

## Build for production
```bash
npm run build
```
Output goes to `dist/`. Update the proxy/base URL in `vite.config.js` or set an env var if deploying the API separately from the frontend.
