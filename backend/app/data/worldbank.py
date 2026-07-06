"""World Bank macro indicators — free, no API key."""
import httpx

from ..cache import get_or_fetch

INDICATORS = [
    ("NY.GDP.MKTP.KD.ZG", "GDP growth (annual %)"),
    ("FP.CPI.TOTL.ZG", "Inflation, CPI (annual %)"),
    ("SL.UEM.TOTL.ZS", "Unemployment (% of labor force)"),
]

_COUNTRY_ISO2 = {
    "United States": "US", "India": "IN", "United Kingdom": "GB", "Germany": "DE",
    "France": "FR", "Japan": "JP", "China": "CN", "Canada": "CA", "Australia": "AU",
    "Brazil": "BR", "South Korea": "KR", "Netherlands": "NL", "Switzerland": "CH",
}


def country_code(ticker: str, country_name: str) -> str:
    if ticker.endswith((".NS", ".BO")):
        return "IN"
    return _COUNTRY_ISO2.get(country_name or "", "US")


def fetch_indicators(iso2: str) -> dict:
    def fetch():
        indicators = []
        for code, name in INDICATORS:
            try:
                r = httpx.get(
                    f"https://api.worldbank.org/v2/country/{iso2}/indicator/{code}",
                    params={"format": "json", "per_page": 10, "date": "2018:2026"},
                    timeout=15,
                )
                rows = [x for x in (r.json()[1] or []) if x["value"] is not None]
                rows.sort(key=lambda x: x["date"])
                if rows:
                    indicators.append({
                        "name": name,
                        "code": code,
                        "latest_value": round(rows[-1]["value"], 2),
                        "latest_year": rows[-1]["date"],
                        "series": {
                            "labels": [x["date"] for x in rows],
                            "values": [round(x["value"], 2) for x in rows],
                        },
                    })
            except Exception:
                continue
        return {"country_iso2": iso2, "indicators": indicators}
    return get_or_fetch(f"worldbank:{iso2}", 604800, fetch)
