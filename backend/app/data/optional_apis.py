"""Optional keyed sources: FRED, NewsAPI, FMP, Alpha Vantage.
Each returns (data_or_none, source_record). Without a key the fetcher
short-circuits and the source record says so — the pipeline never fails."""
import os
from typing import Optional, Tuple

import httpx

from ..cache import get_or_fetch


def _record(name: str, url: str, used_for: str, ok: bool, note: str = "") -> dict:
    return {"name": name, "url": url, "used_for": used_for,
            "status": "ok" if ok else "unavailable", "note": note}


def fred_ten_year_yield() -> Tuple[Optional[float], dict]:
    """US 10Y treasury (DGS10) — used as the US risk-free rate when available."""
    key = os.getenv("FRED_API_KEY")
    if not key:
        return None, _record("FRED", "https://fred.stlouisfed.org", "risk-free rate",
                             False, "FRED_API_KEY not configured; using default rf")
    def fetch():
        r = httpx.get("https://api.stlouisfed.org/fred/series/observations",
                      params={"series_id": "DGS10", "api_key": key, "file_type": "json",
                              "sort_order": "desc", "limit": 5}, timeout=15)
        for obs in r.json().get("observations", []):
            if obs["value"] not in (".", ""):
                return float(obs["value"]) / 100.0
        return None
    try:
        val = get_or_fetch("fred:dgs10", 86400, fetch)
        return val, _record("FRED", "https://fred.stlouisfed.org", "risk-free rate (US 10Y)", val is not None)
    except Exception:
        return None, _record("FRED", "https://fred.stlouisfed.org", "risk-free rate", False, "fetch failed")


def newsapi_headlines(company_name: str) -> Tuple[Optional[list], dict]:
    key = os.getenv("NEWSAPI_KEY")
    if not key:
        return None, _record("NewsAPI", "https://newsapi.org", "news headlines",
                             False, "NEWSAPI_KEY not configured; Yahoo news only")
    def fetch():
        r = httpx.get("https://newsapi.org/v2/everything",
                      params={"q": f'"{company_name}"', "sortBy": "publishedAt",
                              "pageSize": 6, "language": "en", "apiKey": key}, timeout=15)
        arts = r.json().get("articles", [])
        return [{"title": a["title"], "publisher": (a.get("source") or {}).get("name"),
                 "link": a.get("url"), "published_at": a.get("publishedAt")} for a in arts]
    try:
        items = get_or_fetch(f"newsapi:{company_name.lower()}", 3600, fetch)
        return items, _record("NewsAPI", "https://newsapi.org", "news headlines", bool(items))
    except Exception:
        return None, _record("NewsAPI", "https://newsapi.org", "news headlines", False, "fetch failed")


def fmp_peers(ticker: str) -> Tuple[Optional[list], dict]:
    key = os.getenv("FMP_API_KEY")
    if not key:
        return None, _record("Financial Modeling Prep", "https://financialmodelingprep.com",
                             "peer discovery", False, "FMP_API_KEY not configured")
    def fetch():
        r = httpx.get("https://financialmodelingprep.com/api/v4/stock_peers",
                      params={"symbol": ticker, "apikey": key}, timeout=15)
        data = r.json()
        if isinstance(data, list) and data and "peersList" in data[0]:
            return data[0]["peersList"][:6]
        return None
    try:
        peers = get_or_fetch(f"fmp_peers:{ticker}", 86400, fetch)
        return peers, _record("Financial Modeling Prep", "https://financialmodelingprep.com",
                              "peer discovery", bool(peers))
    except Exception:
        return None, _record("Financial Modeling Prep", "https://financialmodelingprep.com",
                             "peer discovery", False, "fetch failed")


def alphavantage_overview(ticker: str) -> Tuple[Optional[dict], dict]:
    """Fallback ratios (EV/EBITDA, PB, margins) when yfinance leaves gaps."""
    key = os.getenv("ALPHAVANTAGE_API_KEY")
    if not key:
        return None, _record("Alpha Vantage", "https://www.alphavantage.co", "ratio fallback",
                             False, "ALPHAVANTAGE_API_KEY not configured")
    def fetch():
        r = httpx.get("https://www.alphavantage.co/query",
                      params={"function": "OVERVIEW", "symbol": ticker, "apikey": key}, timeout=15)
        d = r.json()
        return d if d.get("Symbol") else None
    try:
        d = get_or_fetch(f"av_overview:{ticker}", 86400, fetch)
        return d, _record("Alpha Vantage", "https://www.alphavantage.co", "ratio fallback", bool(d))
    except Exception:
        return None, _record("Alpha Vantage", "https://www.alphavantage.co", "ratio fallback", False, "fetch failed")
