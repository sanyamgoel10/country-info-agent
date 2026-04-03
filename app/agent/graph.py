from langgraph.graph import END, StateGraph

from app.agent.nodes import (
    error_handler,
    fetch_country_data,
    parse_intent,
    synthesize_answer,
)
from app.agent.state import AgentState


def _route_after_parse(state: AgentState) -> str:
    return "error_handler" if state.get("error") else "fetch_country_data"


def _route_after_fetch(state: AgentState) -> str:
    return "error_handler" if state.get("error") else "synthesize_answer"


def _build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("parse_intent", parse_intent)
    graph.add_node("fetch_country_data", fetch_country_data)
    graph.add_node("synthesize_answer", synthesize_answer)
    graph.add_node("error_handler", error_handler)

    graph.set_entry_point("parse_intent")

    graph.add_conditional_edges(
        "parse_intent",
        _route_after_parse,
        {"fetch_country_data": "fetch_country_data", "error_handler": "error_handler"},
    )
    graph.add_conditional_edges(
        "fetch_country_data",
        _route_after_fetch,
        {"synthesize_answer": "synthesize_answer", "error_handler": "error_handler"},
    )

    graph.add_edge("synthesize_answer", END)
    graph.add_edge("error_handler", END)

    return graph.compile()


# Compiled once at import — reused for every request
agent = _build_graph()
