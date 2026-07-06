"""Dashboard Agent: shapes the final JSON contract consumed by the frontend."""
from datetime import datetime, timezone

from .. import llm


def _chart_from_statements(statements: dict, label: str) -> dict:
    block = statements.get("income_statement", {})
    for r in block.get("rows", []):
        if r["label"] == label:
            return {"labels": block["periods"], "values": r["values"]}
    return {"labels": [], "values": []}


def run(state: dict) -> dict:
    profile = state.get("profile") or {}
    statements = state.get("statements") or {}
    dashboard = {
        "meta": {
            "query": state.get("query"),
            "ticker": state.get("ticker"),
            "company_name": state.get("company_name"),
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "llm_mode": "claude" if llm.enabled() else "template",
            "currency": profile.get("currency"),
            "warnings": state.get("warnings") or [],
        },
        "company": {
            "name": profile.get("longName") or profile.get("shortName"),
            "ticker": state.get("ticker"),
            "exchange": profile.get("fullExchangeName") or profile.get("exchange"),
            "sector": profile.get("sector"),
            "industry": profile.get("industry"),
            "description": profile.get("longBusinessSummary"),
            "website": profile.get("website"),
            "country": profile.get("country"),
            "employees": profile.get("fullTimeEmployees"),
            "market_cap": profile.get("marketCap"),
            "price": profile.get("currentPrice") or profile.get("regularMarketPrice"),
            "fifty_two_week_low": profile.get("fiftyTwoWeekLow"),
            "fifty_two_week_high": profile.get("fiftyTwoWeekHigh"),
            "beta": profile.get("beta"),
        },
        "financial_statements": statements,
        "ratios": state.get("ratios") or {},
        "charts": {
            "revenue": _chart_from_statements(statements, "Total Revenue"),
            "ebitda": _chart_from_statements(statements, "EBITDA"),
            "net_income": _chart_from_statements(statements, "Net Income"),
            "price_history": state.get("prices") or {"labels": [], "values": []},
        },
        "macro": state.get("macro") or {},
        "news": state.get("news") or {},
        "forecast": state.get("forecast") or {},
        "dcf": state.get("dcf") or {},
        "relative_valuation": state.get("relative") or {},
        "risk": state.get("risk") or {},
        "recommendation": state.get("recommendation") or {},
        "qa": state.get("qa") or {},
        "sources": state.get("sources") or [],
    }
    return {"dashboard": dashboard}
