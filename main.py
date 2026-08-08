"""
Day 2: wire the specialist agents into a LangGraph graph that runs them
in parallel (fan-out) and merges the results (fan-in).

CLI usage (reviews a git diff):
    python main.py baseline
    python main.py multi

Full-fledged usage (user pastes/uploads any code): see app.py for the
Streamlit UI, which calls build_graph() directly on user-submitted code.
"""

import sys
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from diff_utils import get_local_diff
from agents import (
    baseline_review,
    bug_agent,
    style_agent,
    security_agent,
    summary_agent,
    merge_reviews,
)


class ReviewState(TypedDict):
    code: str
    bugs: str
    style: str
    security: str
    summary: str
    final: str


def bug_node(state: ReviewState) -> dict:
    return {"bugs": bug_agent(state["code"])}


def style_node(state: ReviewState) -> dict:
    return {"style": style_agent(state["code"])}


def security_node(state: ReviewState) -> dict:
    return {"security": security_agent(state["code"])}


def summary_node(state: ReviewState) -> dict:
    return {"summary": summary_agent(state["code"])}


def merge_node(state: ReviewState) -> dict:
    final = merge_reviews(state["summary"], state["bugs"], state["style"], state["security"])
    return {"final": final}


def build_graph():
    graph = StateGraph(ReviewState)
    graph.add_node("bugs", bug_node)
    graph.add_node("style", style_node)
    graph.add_node("security", security_node)
    graph.add_node("summary", summary_node)
    graph.add_node("merge", merge_node)

    # Fan-out: START connects to all four so they run in parallel.
    # Fan-in: all four connect to merge, which waits for all of them.
    graph.add_edge(START, "bugs")
    graph.add_edge(START, "style")
    graph.add_edge(START, "security")
    graph.add_edge(START, "summary")
    graph.add_edge("bugs", "merge")
    graph.add_edge("style", "merge")
    graph.add_edge("security", "merge")
    graph.add_edge("summary", "merge")
    graph.add_edge("merge", END)
    return graph.compile()


def review_code(code: str) -> str:
    """Single entry point used by both the CLI and the Streamlit app."""
    app = build_graph()
    result = app.invoke({"code": code, "bugs": "", "style": "", "security": "", "summary": "", "final": ""})
    return result["final"]


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    diff = get_local_diff(".")

    if not diff.strip():
        print("No diff found. Make a commit or pass a different --against ref.")
        sys.exit(1)

    if mode == "baseline":
        print(baseline_review(diff))
    elif mode == "multi":
        print(review_code(diff))
    else:
        print("Usage: python main.py [baseline|multi]")
