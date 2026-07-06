"""FastAPI entrypoint: POST /api/research runs the agent pipeline."""
import os
import time

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv()  # read backend/.env before any agent checks os.getenv

from . import llm
from .cache import get_or_fetch
from .graph import GRAPH

app = FastAPI(title="IN-EQ — Institutional Equity Research AI", version="0.1.0")

origins = os.getenv("ALLOWED_ORIGINS",
                    "http://localhost:3000,http://localhost:3010,https://tejasgjadhav.github.io").split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins,
                   allow_methods=["*"], allow_headers=["*"])


class ResearchRequest(BaseModel):
    query: str
    fresh: bool = False


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "llm_enabled": llm.enabled(),
        "optional_sources": {
            "fred": bool(os.getenv("FRED_API_KEY")),
            "newsapi": bool(os.getenv("NEWSAPI_KEY")),
            "fmp": bool(os.getenv("FMP_API_KEY")),
            "alphavantage": bool(os.getenv("ALPHAVANTAGE_API_KEY")),
        },
    }


@app.post("/api/research")
def research(req: ResearchRequest):
    started = time.time()

    def run_pipeline():
        state = GRAPH.invoke({"query": req.query})
        if state.get("error"):
            # raising keeps failures out of the cache
            raise HTTPException(status_code=422, detail=state["error"])
        return state["dashboard"]

    if req.fresh:
        result = run_pipeline()
    else:
        result = get_or_fetch(f"dashboard:{req.query.strip().lower()}", 21600, run_pipeline)
    result["meta"]["elapsed_seconds"] = round(time.time() - started, 1)
    return result
