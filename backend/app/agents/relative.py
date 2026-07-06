"""Relative Valuation Agent: peers -> multiples -> peer medians -> implied prices.
Peer discovery tiers: FMP (key) -> Claude (key) -> static sector map -> none."""
import statistics

from .. import llm
from ..data import yahoo
from ..data.optional_apis import fmp_peers

# 4 liquid names per sector; target itself is filtered out
_STATIC_PEERS = {
    "Technology": {"US": ["MSFT", "AAPL", "GOOGL", "NVDA", "META"],
                   "IN": ["TCS.NS", "INFY.NS", "HCLTECH.NS", "WIPRO.NS", "TECHM.NS"]},
    "Financial Services": {"US": ["JPM", "BAC", "WFC", "GS", "MS"],
                           "IN": ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "KOTAKBANK.NS", "AXISBANK.NS"]},
    "Energy": {"US": ["XOM", "CVX", "COP", "SLB"],
               "IN": ["RELIANCE.NS", "ONGC.NS", "BPCL.NS", "IOC.NS"]},
    "Healthcare": {"US": ["JNJ", "PFE", "MRK", "ABBV", "LLY"],
                   "IN": ["SUNPHARMA.NS", "DRREDDY.NS", "CIPLA.NS", "DIVISLAB.NS"]},
    "Consumer Cyclical": {"US": ["AMZN", "TSLA", "HD", "NKE", "MCD"],
                          "IN": ["MARUTI.NS", "TITAN.NS", "M&M.NS", "TATAMOTORS.NS"]},
    "Consumer Defensive": {"US": ["PG", "KO", "PEP", "WMT", "COST"],
                           "IN": ["HINDUNILVR.NS", "ITC.NS", "NESTLEIND.NS", "BRITANNIA.NS"]},
    "Industrials": {"US": ["CAT", "HON", "GE", "UPS", "BA"],
                    "IN": ["LT.NS", "SIEMENS.NS", "ABB.NS", "HAVELLS.NS"]},
    "Communication Services": {"US": ["GOOGL", "META", "NFLX", "DIS", "T"],
                               "IN": ["BHARTIARTL.NS", "IDEA.NS", "TATACOMM.NS"]},
    "Basic Materials": {"US": ["LIN", "SHW", "FCX", "NUE"],
                        "IN": ["TATASTEEL.NS", "HINDALCO.NS", "ULTRACEMCO.NS", "JSWSTEEL.NS"]},
    "Utilities": {"US": ["NEE", "DUK", "SO", "D"],
                  "IN": ["NTPC.NS", "POWERGRID.NS", "TATAPOWER.NS", "ADANIGREEN.NS"]},
    "Real Estate": {"US": ["PLD", "AMT", "SPG", "O"],
                    "IN": ["DLF.NS", "GODREJPROP.NS", "OBEROIRLTY.NS"]},
}


def _discover_peers(ticker: str, profile: dict, sources: list) -> tuple:
    """Return (peer_tickers, peer_source_label)."""
    peers, rec = fmp_peers(ticker)
    sources.append(rec)
    if peers:
        return [p for p in peers if p != ticker][:5], "fmp"

    sector = profile.get("sector")
    name = profile.get("longName") or ticker
    if llm.enabled():
        text = llm.generate(
            f"List 4-6 direct public-market competitors of {name} (ticker {ticker}, "
            f"sector {sector}), listed on the same exchange/country. Respond with ONLY "
            "the Yahoo Finance tickers, comma-separated (e.g. MSFT, GOOGL or TCS.NS, INFY.NS).",
            max_tokens=100,
        )
        if text:
            cands = [t.strip().upper() for t in text.replace("\n", ",").split(",") if 0 < len(t.strip()) <= 12]
            cands = [t for t in cands if t != ticker and " " not in t]
            if cands:
                return cands[:5], "llm"

    region = "IN" if ticker.endswith((".NS", ".BO")) else "US"
    static = _STATIC_PEERS.get(sector or "", {}).get(region, [])
    return [t for t in static if t != ticker][:5], ("static_map" if static else "none")


def _median(vals: list):
    vals = [v for v in vals if v is not None and v > 0]
    return round(statistics.median(vals), 2) if vals else None


def run(state: dict) -> dict:
    ticker = state["ticker"]
    profile = state.get("profile") or {}
    ratios = state.get("ratios") or {}
    sources = []

    peer_tickers, peer_source = _discover_peers(ticker, profile, sources)
    peers = yahoo.fetch_peer_quotes(peer_tickers) if peer_tickers else []
    if peers:
        sources.append(dict(yahoo.YAHOO_SOURCE, used_for="peer multiples"))

    medians = {m: _median([p[m] for p in peers]) for m in ("pe", "ev_ebitda", "ev_sales", "pb")}

    # implied share prices from peer-median multiples
    implied = {}
    eps = profile.get("trailingEps")
    shares = profile.get("sharesOutstanding")
    net_debt = (profile.get("totalDebt") or 0) - (profile.get("totalCash") or 0)
    ebitda = profile.get("ebitda")
    revenue = profile.get("totalRevenue")
    price = profile.get("currentPrice")
    book_per_share = (price / ratios["pb"]) if (price and ratios.get("pb")) else None

    if medians["pe"] and eps and eps > 0:
        implied["pe"] = round(medians["pe"] * eps, 2)
    if medians["ev_ebitda"] and ebitda and shares:
        implied["ev_ebitda"] = round((medians["ev_ebitda"] * ebitda - net_debt) / shares, 2)
    if medians["ev_sales"] and revenue and shares:
        implied["ev_sales"] = round((medians["ev_sales"] * revenue - net_debt) / shares, 2)
    if medians["pb"] and book_per_share:
        implied["pb"] = round(medians["pb"] * book_per_share, 2)

    target = {"ticker": ticker, "name": profile.get("longName"),
              "market_cap": profile.get("marketCap"), "pe": ratios.get("pe"),
              "ev_ebitda": ratios.get("ev_ebitda"), "ev_sales": ratios.get("ev_sales"),
              "pb": ratios.get("pb")}

    note = {"fmp": "Peers from Financial Modeling Prep.",
            "llm": "Peers suggested by Claude and validated via Yahoo Finance.",
            "static_map": "Peers from built-in sector map (add FMP or Anthropic key for smarter discovery).",
            "none": "No peers identified for this sector/region."}[peer_source]

    return {"relative": {"peer_source": peer_source, "peers": peers, "target": target,
                         "peer_medians": medians, "implied_prices": implied, "note": note},
            "sources": sources,
            "warnings": [] if peers else ["Relative valuation limited: no peer data."]}
