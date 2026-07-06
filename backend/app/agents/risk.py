"""Risk Agent: rule-based factor scoring; Claude writes the narrative if available."""
from .. import llm

_LEVELS = {0: "Low", 1: "Medium", 2: "High"}


def _factor(category: str, level: int, comment: str) -> dict:
    return {"category": category, "level": _LEVELS[level], "comment": comment}


def run(state: dict) -> dict:
    profile = state.get("profile") or {}
    ratios = state.get("ratios") or {}
    dcf = state.get("dcf") or {}
    relative = state.get("relative") or {}
    news = state.get("news") or {}
    macro = state.get("macro") or {}
    factors = []

    beta = profile.get("beta")
    lvl = 0 if (beta or 1) < 1.1 else 1 if beta < 1.4 else 2
    factors.append(_factor("Volatility", lvl, f"Beta {beta:.2f}" if beta else "Beta unavailable"))

    de = ratios.get("debt_to_equity")  # yfinance reports as percentage
    de_x = de / 100 if de and de > 10 else de
    lvl = 0 if (de_x or 0) < 0.6 else 1 if de_x < 1.5 else 2
    factors.append(_factor("Leverage", lvl, f"Debt/Equity {de_x:.2f}x" if de_x is not None else "D/E unavailable"))

    pe = ratios.get("pe")
    peer_pe = (relative.get("peer_medians") or {}).get("pe")
    if pe and peer_pe:
        prem = pe / peer_pe - 1
        lvl = 0 if prem < 0.1 else 1 if prem < 0.5 else 2
        factors.append(_factor("Valuation", lvl, f"PE {pe:.1f} vs peer median {peer_pe:.1f} ({prem:+.0%})"))
    else:
        factors.append(_factor("Valuation", 1, "Peer comparison unavailable"))

    margin = ratios.get("net_margin")
    lvl = 0 if (margin or 0) > 0.12 else 1 if (margin or 0) > 0.04 else 2
    factors.append(_factor("Profitability", lvl,
                           f"Net margin {margin:.1%}" if margin is not None else "Margin unavailable"))

    sent = news.get("overall_sentiment", "neutral")
    factors.append(_factor("Sentiment", {"positive": 0, "neutral": 1, "negative": 2}[sent],
                           f"News sentiment {sent}"))

    gdp = next((i for i in macro.get("indicators", []) if "GDP" in i["name"]), None)
    if gdp:
        lvl = 0 if gdp["latest_value"] > 2.5 else 1 if gdp["latest_value"] > 1 else 2
        factors.append(_factor("Macro", lvl, f"GDP growth {gdp['latest_value']}% ({gdp['latest_year']})"))
    else:
        factors.append(_factor("Macro", 1, "Macro data unavailable"))

    avg = sum({"Low": 0, "Medium": 1, "High": 2}[f["level"]] for f in factors) / len(factors)
    overall = "Low" if avg < 0.7 else "Medium" if avg < 1.4 else "High"

    narrative = llm.generate(
        f"You are a risk analyst. Company: {profile.get('longName')} ({state['ticker']}). "
        f"Factor assessment: {factors}. Overall: {overall}. DCF status: {dcf.get('status')}. "
        "Write one tight paragraph (max 90 words) on the key risks an investor should watch.",
        max_tokens=250,
    ) or (f"Overall {overall} risk. Key flags: "
          + "; ".join(f"{f['category']} {f['level']} ({f['comment']})" for f in factors if f["level"] != "Low")
          + ". (Set ANTHROPIC_API_KEY for narrative analysis.)")

    return {"risk": {"overall": overall, "factors": factors, "narrative": narrative}}
