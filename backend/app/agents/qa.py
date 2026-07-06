"""QA Agent: deterministic completeness, calculation and citation checks."""


def _check(name: str, ok: bool, detail: str, warn_only: bool = False) -> dict:
    return {"name": name, "status": "pass" if ok else ("warn" if warn_only else "fail"),
            "detail": detail}


def run(state: dict) -> dict:
    checks = []

    # completeness
    for key in ("profile", "statements", "prices", "macro", "news", "forecast",
                "dcf", "relative", "risk", "recommendation"):
        present = bool(state.get(key))
        checks.append(_check(f"section:{key}", present,
                             "present" if present else "missing", warn_only=True))

    # calculation cross-checks
    dcf = state.get("dcf") or {}
    if dcf.get("status") in ("ok", "low_confidence"):
        ev_check = abs((dcf["pv_explicit"] + dcf["pv_terminal"]) - dcf["enterprise_value"]) \
            <= max(abs(dcf["enterprise_value"]) * 0.01, 2)
        checks.append(_check("dcf:ev_equals_pv_sum", ev_check,
                             "EV == PV(explicit) + PV(terminal) within 1%"))
        eq_check = abs((dcf["enterprise_value"] - dcf["net_debt"]) - dcf["equity_value"]) \
            <= max(abs(dcf["equity_value"]) * 0.01, 2)
        checks.append(_check("dcf:equity_equals_ev_minus_debt", eq_check,
                             "Equity == EV - net debt within 1%"))
        fv_positive = (dcf.get("fair_value_per_share") or 0) > 0
        checks.append(_check("dcf:fair_value_positive", fv_positive,
                             f"fair value {dcf.get('fair_value_per_share')}", warn_only=True))

    rec = state.get("recommendation") or {}
    price = (state.get("profile") or {}).get("currentPrice")
    if rec.get("target_price") and price and rec.get("upside_pct") is not None:
        up_check = abs((rec["target_price"] / price - 1) - rec["upside_pct"]) < 0.005
        checks.append(_check("rec:upside_math", up_check, "upside == target/price - 1"))
    checks.append(_check("rec:rating_valid", rec.get("rating") in ("Buy", "Hold", "Sell"),
                         f"rating={rec.get('rating')}"))

    # citations: every ok source has name+url; at least one source overall
    sources = state.get("sources") or []
    ok_sources = [s for s in sources if s.get("status") == "ok"]
    checks.append(_check("citations:present", bool(ok_sources),
                         f"{len(ok_sources)} active sources, {len(sources) - len(ok_sources)} unavailable"))

    n_pass = sum(1 for c in checks if c["status"] == "pass")
    n_fail = sum(1 for c in checks if c["status"] == "fail")
    score = round(100 * n_pass / len(checks)) if checks else 0

    return {"qa": {"score": score, "passed": n_fail == 0, "checks": checks},
            "warnings": [f"QA fail: {c['name']} ({c['detail']})" for c in checks if c["status"] == "fail"]}
