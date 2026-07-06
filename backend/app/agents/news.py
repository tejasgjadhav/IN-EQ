"""News Agent: Yahoo headlines (+NewsAPI when key present) + sentiment.
Sentiment uses Claude when available, else a keyword heuristic."""
from .. import llm
from ..data import yahoo
from ..data.optional_apis import newsapi_headlines

_POS = ("beat", "beats", "surge", "record", "upgrade", "growth", "profit", "rally",
        "strong", "wins", "buy", "outperform", "jumps", "soars", "expands")
_NEG = ("miss", "misses", "fall", "falls", "downgrade", "loss", "lawsuit", "probe",
        "weak", "cuts", "sell", "underperform", "drops", "plunge", "recall", "fraud")


def _keyword_sentiment(titles: list) -> str:
    score = 0
    for t in titles:
        tl = (t or "").lower()
        score += sum(w in tl for w in _POS) - sum(w in tl for w in _NEG)
    return "positive" if score > 1 else "negative" if score < -1 else "neutral"


def run(state: dict) -> dict:
    ticker = state["ticker"]
    name = state.get("company_name") or ticker
    items = yahoo.fetch_news(ticker)
    sources = [dict(yahoo.YAHOO_SOURCE, used_for="news headlines")]

    extra, rec = newsapi_headlines(name)
    sources.append(rec)
    if extra:
        seen = {i["title"] for i in items}
        items += [a for a in extra if a["title"] not in seen][:4]

    titles = [i["title"] for i in items]
    overall = _keyword_sentiment(titles)
    summary = None
    if titles:
        text = llm.generate(
            f"You are an equity research analyst. Recent headlines for {name} ({ticker}):\n"
            + "\n".join(f"- {t}" for t in titles[:10])
            + "\n\nIn 2-3 sentences, summarize the news flow and its likely impact on the "
              "stock. End with exactly one word on its own line: POSITIVE, NEUTRAL or NEGATIVE.",
            max_tokens=300,
        )
        if text:
            lines = text.strip().splitlines()
            last = lines[-1].strip().upper()
            if last in ("POSITIVE", "NEUTRAL", "NEGATIVE"):
                overall = last.lower()
                summary = "\n".join(lines[:-1]).strip()
            else:
                summary = text
    if not summary:
        summary = (f"{len(titles)} recent headlines; keyword-based sentiment reads "
                   f"{overall}. (Set ANTHROPIC_API_KEY for an analyst-style summary.)"
                   if titles else "No recent news found.")

    return {
        "news": {"items": items, "summary": summary, "overall_sentiment": overall,
                 "note": "" if titles else "No headlines available."},
        "sources": sources,
        "warnings": [] if titles else ["No news headlines found."],
    }
