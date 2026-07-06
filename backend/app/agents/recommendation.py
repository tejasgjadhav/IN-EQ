"""Recommendation Agent: blended target price -> Buy/Hold/Sell + thesis."""
from .. import llm

DCF_WEIGHT, REL_WEIGHT = 0.6, 0.4


def run(state: dict) -> dict:
    profile = state.get("profile") or {}
    dcf = state.get("dcf") or {}
    relative = state.get("relative") or {}
    risk = state.get("risk") or {}
    news = state.get("news") or {}
    price = profile.get("currentPrice") or profile.get("regularMarketPrice")

    dcf_fv = dcf.get("fair_value_per_share") if dcf.get("status") in ("ok", "low_confidence") else None
    implied = list((relative.get("implied_prices") or {}).values())
    rel_fv = sum(implied) / len(implied) if implied else None

    w_dcf, w_rel = DCF_WEIGHT, REL_WEIGHT
    if dcf.get("status") == "low_confidence":
        w_dcf, w_rel = 0.3, 0.7  # financials: lean on multiples
    if dcf_fv and rel_fv:
        target = w_dcf * dcf_fv + w_rel * rel_fv
        blend = {"dcf_weight": w_dcf, "relative_weight": w_rel}
    elif dcf_fv:
        target, blend = dcf_fv, {"dcf_weight": 1.0, "relative_weight": 0.0}
    elif rel_fv:
        target, blend = rel_fv, {"dcf_weight": 0.0, "relative_weight": 1.0}
    else:
        return {"recommendation": {"rating": "Hold", "target_price": None, "upside_pct": None,
                                   "blend": None, "thesis": "Insufficient data to set a target price.",
                                   "key_drivers": [], "key_risks": []},
                "warnings": ["No valuation available; defaulted to Hold."]}

    upside = target / price - 1 if price else None
    rating = "Hold"
    if upside is not None:
        rating = "Buy" if upside > 0.15 else "Sell" if upside < -0.15 else "Hold"

    name = profile.get("longName") or state["ticker"]
    cur = profile.get("currency") or ""
    thesis = llm.generate(
        f"You are a sell-side equity analyst. Write a 3-4 sentence investment thesis for "
        f"{name} ({state['ticker']}).\nFacts: price {cur}{price}, blended target {cur}{target:.2f} "
        f"({upside:+.1%} vs price), rating {rating}. DCF fair value: {dcf_fv}. "
        f"Peer-implied value: {rel_fv}. Overall risk: {risk.get('overall')}. "
        f"News sentiment: {news.get('overall_sentiment')}. Sector: {profile.get('sector')}. "
        "Be specific and balanced; no disclaimers.",
        max_tokens=350,
    ) or (f"{rating}: blended target {cur}{target:.2f} vs current {cur}{price} ({upside:+.1%}) "
          f"from DCF ({dcf_fv}) and peer multiples ({rel_fv and round(rel_fv, 2)}); "
          f"overall risk {risk.get('overall')}, news sentiment {news.get('overall_sentiment')}. "
          "(Set ANTHROPIC_API_KEY for a narrative thesis.)")

    drivers, risks = [], []
    if dcf_fv and price and dcf_fv > price:
        drivers.append("DCF fair value above market price")
    if news.get("overall_sentiment") == "positive":
        drivers.append("Positive news flow")
    for f in (risk.get("factors") or []):
        if f["level"] == "High":
            risks.append(f"{f['category']}: {f['comment']}")

    return {"recommendation": {
        "rating": rating,
        "target_price": round(target, 2),
        "upside_pct": round(upside, 4) if upside is not None else None,
        "blend": blend,
        "thesis": thesis,
        "key_drivers": drivers,
        "key_risks": risks[:4],
    }}
