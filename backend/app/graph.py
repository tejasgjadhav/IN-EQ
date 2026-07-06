"""LangGraph wiring.

director -> financial -> macro -> [news | forecast -> dcf | relative] -> risk
        -> recommendation -> qa -> dashboard

macro runs before the fan-out because forecast uses its risk-free rate and it
is a single cached HTTP call. news / dcf-chain / relative run concurrently.
"""
from langgraph.graph import END, START, StateGraph

from .agents import (dashboard, dcf, director, financial_data, forecast, macro,
                     news, qa, recommendation, relative, risk)
from .state import ResearchState


def _guard(agent_run):
    """Skip downstream agents once a fatal error is set."""
    def node(state):
        if state.get("error"):
            return {}
        return agent_run(state)
    return node


def build_graph():
    g = StateGraph(ResearchState)
    g.add_node("director", director.run)
    g.add_node("financial", _guard(financial_data.run))
    g.add_node("macro", _guard(macro.run))
    g.add_node("news", _guard(news.run))
    g.add_node("forecast", _guard(forecast.run))
    g.add_node("dcf", _guard(dcf.run))
    g.add_node("relative", _guard(relative.run))
    g.add_node("risk", _guard(risk.run))
    g.add_node("recommendation", _guard(recommendation.run))
    g.add_node("qa", _guard(qa.run))
    g.add_node("dashboard", _guard(dashboard.run))

    g.add_edge(START, "director")
    g.add_edge("director", "financial")
    g.add_edge("financial", "macro")
    # parallel band
    g.add_edge("macro", "news")
    g.add_edge("macro", "forecast")
    g.add_edge("macro", "relative")
    g.add_edge("forecast", "dcf")
    # join: risk waits for all three branches
    g.add_edge(["news", "dcf", "relative"], "risk")
    g.add_edge("risk", "recommendation")
    g.add_edge("recommendation", "qa")
    g.add_edge("qa", "dashboard")
    g.add_edge("dashboard", END)
    return g.compile()


GRAPH = build_graph()
