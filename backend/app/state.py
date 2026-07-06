"""Shared LangGraph state passed between agents."""
import operator
from typing import Annotated, Any, TypedDict


class ResearchState(TypedDict, total=False):
    # input / director
    query: str
    ticker: str
    company_name: str
    error: str

    # financial data agent
    profile: dict
    statements: dict          # income / balance / cashflow rows by year
    ratios: dict
    prices: dict              # dates + close for chart

    # macro agent
    macro: dict

    # news agent
    news: dict                # articles + sentiment

    # valuation chain
    forecast: dict            # 5-year assumptions
    dcf: dict
    relative: dict

    # judgment agents
    risk: dict
    recommendation: dict
    qa: dict

    # citations + warnings accumulated by every agent (parallel-safe reducers)
    sources: Annotated[list[dict], operator.add]
    warnings: Annotated[list[str], operator.add]

    # final shaped payload
    dashboard: dict[str, Any]
