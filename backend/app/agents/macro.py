"""Macro Agent: World Bank indicators (no key) + FRED 10Y when key present."""
from ..data import worldbank
from ..data.optional_apis import fred_ten_year_yield


def run(state: dict) -> dict:
    ticker = state["ticker"]
    profile = state.get("profile") or {}
    iso2 = worldbank.country_code(ticker, profile.get("country"))
    try:
        macro = worldbank.fetch_indicators(iso2)
        wb_ok = bool(macro["indicators"])
    except Exception:
        macro = {"country_iso2": iso2, "indicators": []}
        wb_ok = False

    rf, fred_rec = fred_ten_year_yield()
    macro["us_10y_yield"] = rf
    macro["note"] = "" if wb_ok else "World Bank indicators unavailable."

    return {
        "macro": macro,
        "sources": [
            {"name": "World Bank", "url": "https://data.worldbank.org",
             "used_for": f"macro indicators ({iso2})", "status": "ok" if wb_ok else "unavailable"},
            fred_rec,
        ],
        "warnings": [] if wb_ok else ["Macro indicators could not be fetched."],
    }
