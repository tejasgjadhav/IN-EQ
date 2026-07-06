"""Forecast Agent: deterministic 5-year assumptions from reported history."""


def _row(statements: dict, block: str, label: str) -> list:
    for r in statements.get(block, {}).get("rows", []):
        if r["label"] == label:
            return r["values"]
    return []


def _clip(v, lo, hi):
    return max(lo, min(hi, v))


def run(state: dict) -> dict:
    profile = state.get("profile") or {}
    statements = state.get("statements") or {}
    ticker = state["ticker"]
    is_india = ticker.endswith((".NS", ".BO"))

    revenues = [v for v in _row(statements, "income_statement", "Total Revenue") if v]
    # revenue CAGR over available history, clipped to a sane band
    if len(revenues) >= 2 and revenues[0] > 0:
        years = len(revenues) - 1
        cagr = (revenues[-1] / revenues[0]) ** (1 / years) - 1
    else:
        cagr = profile.get("revenueGrowth") or 0.05
    g1 = _clip(cagr, -0.05, 0.25)
    terminal_growth = 0.04 if is_india else 0.025
    # decay year-1 growth linearly toward a 4% steady state by year 5
    growth_path = [g1 + (0.04 - g1) * i / 4 for i in range(5)]

    # EBIT margin: average of reported EBIT/revenue, fallback to profile margins
    ebits = _row(statements, "income_statement", "EBIT")
    margins = [e / r for e, r in zip(ebits, revenues) if e and r]
    ebit_margin = _clip(sum(margins) / len(margins), 0.02, 0.60) if margins else \
        _clip((profile.get("ebitdaMargins") or 0.15) * 0.8, 0.02, 0.60)

    # effective tax rate from pretax vs net income
    pretax = _row(statements, "income_statement", "Pretax Income")
    tax = _row(statements, "income_statement", "Tax Provision")
    rates = [t / p for t, p in zip(tax, pretax) if t and p and p > 0]
    tax_rate = _clip(sum(rates) / len(rates), 0.15, 0.35) if rates else 0.25

    # capex and D&A as % of revenue
    capex = [abs(v) for v in _row(statements, "cash_flow", "Capital Expenditure") if v]
    da = [v for v in _row(statements, "cash_flow", "Depreciation And Amortization") if v]
    capex_pct = _clip(capex[-1] / revenues[-1], 0.01, 0.25) if capex and revenues else 0.05
    da_pct = _clip(da[-1] / revenues[-1], 0.01, 0.25) if da and revenues else 0.04
    nwc_pct = 0.02  # incremental working capital as % of incremental revenue

    # WACC: CAPM with region defaults; FRED 10Y (if fetched) overrides US rf
    macro = state.get("macro") or {}
    rf = macro.get("us_10y_yield") if not is_india else None
    rf = rf or (0.07 if is_india else 0.043)
    beta = profile.get("beta") or 1.0
    wacc = _clip(rf + beta * 0.05, 0.07, 0.16)

    return {"forecast": {
        "assumptions": {
            "revenue_growth": [round(g, 4) for g in growth_path],
            "ebit_margin": round(ebit_margin, 4),
            "tax_rate": round(tax_rate, 4),
            "capex_pct": round(capex_pct, 4),
            "da_pct": round(da_pct, 4),
            "nwc_pct": nwc_pct,
            "risk_free_rate": round(rf, 4),
            "beta": round(beta, 2),
            "wacc": round(wacc, 4),
            "terminal_growth": terminal_growth,
        },
        "base_revenue": revenues[-1] if revenues else profile.get("totalRevenue"),
        "method_note": ("Deterministic assumptions: revenue CAGR decayed to steady state, "
                        "historical EBIT margin and effective tax rate, CAPM WACC."),
    }}
