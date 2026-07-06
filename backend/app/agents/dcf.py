"""DCF Agent: simplified 5-year FCF + Gordon terminal value. Deterministic."""


def run(state: dict) -> dict:
    profile = state.get("profile") or {}
    fc = (state.get("forecast") or {}).get("assumptions")
    base_rev = (state.get("forecast") or {}).get("base_revenue")
    price = profile.get("currentPrice") or profile.get("regularMarketPrice")
    shares = profile.get("sharesOutstanding")

    if not (fc and base_rev and shares):
        return {"dcf": {"status": "unavailable",
                        "note": "Insufficient data for DCF (missing revenue history or share count)."},
                "warnings": ["DCF skipped: insufficient data."]}

    wacc, tg = fc["wacc"], fc["terminal_growth"]
    if wacc - tg < 0.01:
        wacc = tg + 0.02  # guard: discount rate must exceed terminal growth

    schedule, rev, pv_explicit = [], base_rev, 0.0
    for yr in range(1, 6):
        rev_prev = rev
        rev = rev * (1 + fc["revenue_growth"][yr - 1])
        ebit = rev * fc["ebit_margin"]
        nopat = ebit * (1 - fc["tax_rate"])
        fcf = nopat + rev * fc["da_pct"] - rev * fc["capex_pct"] - (rev - rev_prev) * fc["nwc_pct"]
        pv = fcf / (1 + wacc) ** yr
        pv_explicit += pv
        schedule.append({"year": yr, "revenue": round(rev), "ebit": round(ebit),
                         "nopat": round(nopat), "fcf": round(fcf), "pv_fcf": round(pv)})

    fcf5 = schedule[-1]["fcf"]
    terminal_value = fcf5 * (1 + tg) / (wacc - tg)
    pv_terminal = terminal_value / (1 + wacc) ** 5
    ev = pv_explicit + pv_terminal
    net_debt = (profile.get("totalDebt") or 0) - (profile.get("totalCash") or 0)
    equity_value = ev - net_debt
    fair_value = equity_value / shares
    upside = (fair_value / price - 1) if price else None

    # 5x5 sensitivity: WACC +/-1%, terminal growth +/-0.5%
    wacc_axis = [round(wacc + d, 4) for d in (-0.01, -0.005, 0, 0.005, 0.01)]
    tg_axis = [round(tg + d, 4) for d in (-0.005, -0.0025, 0, 0.0025, 0.005)]
    matrix = []
    for w in wacc_axis:
        row = []
        for g in tg_axis:
            if w - g < 0.01:
                row.append(None)
                continue
            tv = fcf5 * (1 + g) / (w - g) / (1 + w) ** 5
            pv_exp = sum(s["fcf"] / (1 + w) ** s["year"] for s in schedule)
            row.append(round((pv_exp + tv - net_debt) / shares, 2))
        matrix.append(row)

    status = "ok"
    note = "Simplified 5-year FCF DCF with Gordon terminal value."
    if (profile.get("sector") or "") == "Financial Services":
        status = "low_confidence"
        note += " FCF-based DCF is unreliable for financials; weight relative valuation instead."

    return {"dcf": {
        "status": status,
        "enterprise_value": round(ev),
        "net_debt": round(net_debt),
        "equity_value": round(equity_value),
        "shares_outstanding": shares,
        "fair_value_per_share": round(fair_value, 2),
        "current_price": price,
        "upside_pct": round(upside, 4) if upside is not None else None,
        "pv_explicit": round(pv_explicit),
        "pv_terminal": round(pv_terminal),
        "schedule": schedule,
        "sensitivity": {"wacc_values": wacc_axis, "tg_values": tg_axis, "matrix": matrix},
        "note": note,
    }}
