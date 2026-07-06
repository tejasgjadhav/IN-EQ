"""All yfinance fetchers. Every lookup is defensive: missing fields become
None, never exceptions. Results are cached on disk (see cache.py)."""
import math
import time
from typing import Optional

import yfinance as yf

from ..cache import get_or_fetch

YAHOO_SOURCE = {"name": "Yahoo Finance", "url": "https://finance.yahoo.com", "status": "ok"}


def _clean(v):
    """NaN/inf -> None so the payload is valid JSON."""
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    return v


def resolve_ticker(query: str) -> Optional[dict]:
    """Company name or ticker -> {ticker, name, exchange}. None if not found."""
    def fetch():
        q = query.strip()
        # try as a literal ticker first (fast path for AAPL / RELIANCE.NS)
        try:
            fi = yf.Ticker(q.upper()).fast_info
            if fi.get("lastPrice"):
                return {"ticker": q.upper(), "name": None}
        except Exception:
            pass
        try:
            for hit in yf.Search(q).quotes:
                if hit.get("quoteType") == "EQUITY":
                    return {"ticker": hit["symbol"], "name": hit.get("shortname") or hit.get("longname")}
        except Exception:
            pass
        return None
    return get_or_fetch(f"resolve:{query.lower()}", 86400, fetch)


def fetch_profile(ticker: str) -> dict:
    """info dict trimmed to what the pipeline needs."""
    def fetch():
        info = yf.Ticker(ticker).info
        keys = [
            "longName", "shortName", "sector", "industry", "longBusinessSummary",
            "exchange", "fullExchangeName", "currency", "financialCurrency", "country",
            "website", "fullTimeEmployees", "marketCap", "currentPrice",
            "regularMarketPrice", "beta", "trailingPE", "forwardPE", "priceToBook",
            "enterpriseToEbitda", "enterpriseToRevenue", "returnOnEquity",
            "profitMargins", "ebitdaMargins", "debtToEquity", "currentRatio",
            "dividendYield", "sharesOutstanding", "totalDebt", "totalCash",
            "fiftyTwoWeekHigh", "fiftyTwoWeekLow", "trailingEps", "ebitda",
            "totalRevenue", "earningsGrowth", "revenueGrowth",
        ]
        return {k: _clean(info.get(k)) for k in keys}
    return get_or_fetch(f"profile:{ticker}", 21600, fetch)


# statement rows we surface, in display order
_INCOME_ROWS = ["Total Revenue", "Gross Profit", "Operating Income", "EBITDA",
                "EBIT", "Pretax Income", "Tax Provision", "Net Income"]
_BALANCE_ROWS = ["Total Assets", "Total Debt", "Cash And Cash Equivalents",
                 "Current Assets", "Current Liabilities", "Stockholders Equity"]
_CASHFLOW_ROWS = ["Operating Cash Flow", "Capital Expenditure", "Free Cash Flow",
                  "Change In Working Capital", "Depreciation And Amortization"]


def _frame_to_rows(df, wanted: list) -> dict:
    if df is None or df.empty:
        return {"periods": [], "rows": []}
    cols = list(df.columns)[:5][::-1]  # oldest -> newest, max 5 FYs
    periods = [f"FY{c.year}" for c in cols]
    rows = []
    for label in wanted:
        if label in df.index:
            vals = [_clean(float(df.loc[label, c])) if df.loc[label, c] == df.loc[label, c] else None for c in cols]
        else:
            vals = [None] * len(cols)
        rows.append({"label": label, "values": vals})
    # drop fiscal years where every surfaced row is empty (yfinance pads old FYs)
    keep = [i for i in range(len(cols)) if any(r["values"][i] is not None for r in rows)]
    periods = [periods[i] for i in keep]
    for r in rows:
        r["values"] = [r["values"][i] for i in keep]
    return {"periods": periods, "rows": rows}


def fetch_statements(ticker: str) -> dict:
    def fetch():
        t = yf.Ticker(ticker)
        return {
            "income_statement": _frame_to_rows(t.income_stmt, _INCOME_ROWS),
            "balance_sheet": _frame_to_rows(t.balance_sheet, _BALANCE_ROWS),
            "cash_flow": _frame_to_rows(t.cashflow, _CASHFLOW_ROWS),
        }
    return get_or_fetch(f"statements:{ticker}", 86400, fetch)


def fetch_prices(ticker: str) -> dict:
    """5y monthly closes for the price chart."""
    def fetch():
        h = yf.Ticker(ticker).history(period="5y", interval="1mo")
        if h.empty:
            return {"labels": [], "values": []}
        return {
            "labels": [d.strftime("%Y-%m") for d in h.index],
            "values": [_clean(round(float(v), 2)) for v in h["Close"]],
        }
    return get_or_fetch(f"prices:{ticker}", 21600, fetch)


def fetch_news(ticker: str) -> list:
    """Yahoo news items, normalized across old/new yfinance shapes."""
    def fetch():
        items = []
        try:
            raw = yf.Ticker(ticker).news or []
        except Exception:
            raw = []
        for it in raw[:8]:
            c = it.get("content", it)  # new shape nests under "content"
            url = (c.get("canonicalUrl") or {}).get("url") if isinstance(c.get("canonicalUrl"), dict) else c.get("link")
            provider = (c.get("provider") or {}).get("displayName") if isinstance(c.get("provider"), dict) else c.get("publisher")
            items.append({
                "title": c.get("title"),
                "publisher": provider,
                "link": url,
                "published_at": c.get("pubDate") or c.get("providerPublishTime"),
            })
        return [i for i in items if i["title"]]
    return get_or_fetch(f"news:{ticker}", 3600, fetch)


def fetch_peer_quote(ticker: str) -> dict:
    """Multiples for one peer. Cached 24h; sequential callers should sleep."""
    def fetch():
        info = yf.Ticker(ticker).info
        return {
            "ticker": ticker,
            "name": _clean(info.get("shortName") or info.get("longName")),
            "market_cap": _clean(info.get("marketCap")),
            "pe": _clean(info.get("trailingPE")),
            "ev_ebitda": _clean(info.get("enterpriseToEbitda")),
            "ev_sales": _clean(info.get("enterpriseToRevenue")),
            "pb": _clean(info.get("priceToBook")),
        }
    return get_or_fetch(f"peer:{ticker}", 86400, fetch)


def fetch_peer_quotes(tickers: list) -> list:
    out = []
    for tk in tickers:
        try:
            q = fetch_peer_quote(tk)
            if q.get("market_cap"):
                out.append(q)
            time.sleep(0.3)
        except Exception:
            continue
    return out
