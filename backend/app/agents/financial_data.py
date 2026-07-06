"""Financial Data Agent: profile, statements, ratios, price history."""
from ..data import yahoo
from ..data.optional_apis import alphavantage_overview


def run(state: dict) -> dict:
    ticker = state["ticker"]
    try:
        profile = yahoo.fetch_profile(ticker)
        statements = yahoo.fetch_statements(ticker)
        prices = yahoo.fetch_prices(ticker)
    except Exception as e:
        return {"error": f"Failed to fetch financial data for {ticker}: {e}"}

    ratios = {
        "pe": profile.get("trailingPE"),
        "forward_pe": profile.get("forwardPE"),
        "pb": profile.get("priceToBook"),
        "ev_ebitda": profile.get("enterpriseToEbitda"),
        "ev_sales": profile.get("enterpriseToRevenue"),
        "roe": profile.get("returnOnEquity"),
        "net_margin": profile.get("profitMargins"),
        "ebitda_margin": profile.get("ebitdaMargins"),
        "debt_to_equity": profile.get("debtToEquity"),
        "current_ratio": profile.get("currentRatio"),
        "dividend_yield": profile.get("dividendYield"),
    }
    sources = [dict(yahoo.YAHOO_SOURCE, used_for="profile, statements, prices")]
    warnings = []

    # Alpha Vantage fills ratio gaps when a key is configured (US tickers only)
    missing = [k for k, v in ratios.items() if v is None]
    if missing and "." not in ticker:
        av, rec = alphavantage_overview(ticker)
        sources.append(rec)
        if av:
            av_map = {"pe": "PERatio", "forward_pe": "ForwardPE", "pb": "PriceToBookRatio",
                      "ev_ebitda": "EVToEBITDA", "ev_sales": "EVToRevenue",
                      "roe": "ReturnOnEquityTTM", "net_margin": "ProfitMargin"}
            for k in missing:
                raw = av.get(av_map.get(k, ""), None)
                try:
                    ratios[k] = float(raw)
                except (TypeError, ValueError):
                    pass

    if not statements["income_statement"]["periods"]:
        warnings.append("No annual income statement data available from Yahoo Finance.")

    name = profile.get("longName") or profile.get("shortName") or state.get("company_name")
    return {"profile": profile, "statements": statements, "ratios": ratios,
            "prices": prices, "company_name": name,
            "sources": sources, "warnings": warnings}
