"""Research Director: validates the query and resolves it to a ticker."""
from ..data import yahoo


def run(state: dict) -> dict:
    query = (state.get("query") or "").strip()
    if not query or len(query) > 80:
        return {"error": "Please enter a company name or ticker (1-80 characters)."}
    hit = yahoo.resolve_ticker(query)
    if not hit:
        return {"error": f"Could not resolve '{query}' to a listed company. "
                         "Try the exact ticker (e.g. AAPL, RELIANCE.NS)."}
    return {"ticker": hit["ticker"], "company_name": hit.get("name") or query}
