# IN-EQ — Institutional Equity Research AI

Enter a company name or ticker; a multi-agent pipeline fetches financial data,
runs a simplified DCF, compares peers, scores risk, and issues a Buy/Hold/Sell
recommendation — then renders it all on an interactive dashboard.

**It runs end-to-end with zero API keys** (yfinance + World Bank need none).
Optional keys unlock richer output (see [Configuration](#configuration)).

## Architecture

```
React / Next.js frontend  ──POST /api/research──►  FastAPI backend
                                                        │
                                                   LangGraph pipeline
                                                        │
   director → financial ─┬─ news ───────────────┐
                         ├─ forecast → dcf ──────┤
                         └─ relative ────────────┤
                            macro ───────────────┴─► risk → recommendation → qa → dashboard
```

Eleven agents (`backend/app/agents/`):

| Agent | Role |
|---|---|
| Research Director | validates input, resolves the ticker |
| Financial Data | profile, statements, ratios, prices (yfinance) |
| Macro | World Bank indicators (+ FRED 10Y if key) |
| News | Yahoo headlines (+ NewsAPI if key) + sentiment |
| Forecast | deterministic 5-year assumptions |
| DCF | 5-year FCF + Gordon terminal value + sensitivity |
| Relative Valuation | peers → PE, EV/EBITDA, EV/Sales, P/B → implied prices |
| Risk | rule-based Low/Medium/High across 6 factors |
| Recommendation | blended target price → Buy/Hold/Sell + thesis |
| QA | completeness, calculation and citation checks |
| Dashboard | shapes the final JSON contract |

**Hybrid LLM design:** all valuation math is deterministic (pandas/NumPy).
Claude (`claude-sonnet-5`) is used only for news sentiment, the risk narrative,
the recommendation thesis and LLM peer discovery. Without `ANTHROPIC_API_KEY`
the app runs in "template mode" — every LLM call has a templated fallback.

## Tech stack

- **Backend:** FastAPI, LangGraph, Pandas, NumPy, yfinance, httpx
- **Frontend:** Next.js (App Router) + TypeScript + Tailwind + Chart.js
- **Cache:** on-disk JSON with TTL (`backend/app/cache.py`) — swap for Supabase later
- **Deploy:** GitHub Pages (frontend static export) + Render (backend)

## Run locally

Requires Python 3.11+ and Node 20+.

**Backend** (port 8000):
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate   # or: uv venv .venv
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend** (port 3000):
```bash
cd frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm run dev
```

Open http://localhost:3000 and search `AAPL`, `Microsoft` or `RELIANCE.NS`.
A cold research run takes ~10-40s; results are cached for 6 hours.

> This repo ships `.claude/launch.json` configs that run the backend on **8010**
> and frontend on **3010** to avoid clashing with other local servers.

## Configuration

All keys are **optional**. Copy `.env.example` to `backend/.env` and fill in any
you have:

| Key | Unlocks |
|---|---|
| `ANTHROPIC_API_KEY` | Claude narratives + LLM peer discovery |
| `FRED_API_KEY` | US 10Y treasury as the risk-free rate |
| `NEWSAPI_KEY` | extra headlines beyond Yahoo |
| `FMP_API_KEY` | peer discovery via FMP |
| `ALPHAVANTAGE_API_KEY` | ratio fallback (US tickers) |

Each source degrades gracefully: a missing key shows as an "unavailable" source
in the dashboard's Sources & QA section rather than breaking the run.

## Deploy

Config is committed; wire up the accounts when ready.

**Backend → Render:** New → Blueprint, point at this repo (`render.yaml` is at the
root). Add any API keys as environment variables in the Render dashboard. Note the
service URL, e.g. `https://in-eq-backend.onrender.com`. (Free tier cold-starts add
~50s to the first request.)

**Frontend → GitHub Pages:**
1. Repo → Settings → Pages → Source: **GitHub Actions**.
2. Repo → Settings → Secrets and variables → Actions → Variables → add
   `API_URL` = your Render backend URL.
3. Push to `main`. `.github/workflows/deploy-frontend.yml` builds a static export
   with `basePath=/IN-EQ` and publishes to
   `https://<user>.github.io/IN-EQ/`.

## Disclaimer

Automated research for educational purposes — **not investment advice.**
