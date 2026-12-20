"""LangGraph state machine: classify -> route -> call -> log."""

from __future__ import annotations

from pathlib import Path
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from model_router.classify import classify_task
from model_router.config import get_lane
from model_router.gateway import complete
from model_router.usage_log import log_call


class RouterState(TypedDict, total=False):
    task: str
    lane: str
    scores: dict[str, int]
    model: str
    response: str
    prompt_tokens: int
    completion_tokens: int
    cost_usd: float
    mock: bool
    log_entry: dict


def _classify(state: RouterState) -> RouterState:
    lane, scores = classify_task(state["task"])
    return {"lane": lane, "scores": scores}


def _route(state: RouterState) -> RouterState:
    lane = get_lane(state["lane"])
    return {"model": lane.model}


def _call(state: RouterState) -> RouterState:
    lane = get_lane(state["lane"])
    result = complete(lane, state["task"])
    return {
        "response": result.text,
        "model": result.model,
        "prompt_tokens": result.prompt_tokens,
        "completion_tokens": result.completion_tokens,
        "cost_usd": result.cost_usd,
        "mock": result.mock,
    }


def _log(state: RouterState) -> RouterState:
    entry = log_call(
        task=state["task"],
        lane=state["lane"],
        model=state["model"],
        prompt_tokens=state["prompt_tokens"],
        completion_tokens=state["completion_tokens"],
        cost_usd=state["cost_usd"],
        mock=state["mock"],
    )
    return {"log_entry": entry}


def build_graph():
    graph = StateGraph(RouterState)
    graph.add_node("classify", _classify)
    graph.add_node("route", _route)
    graph.add_node("call", _call)
    graph.add_node("log", _log)
    graph.add_edge(START, "classify")
    graph.add_edge("classify", "route")
    graph.add_edge("route", "call")
    graph.add_edge("call", "log")
    graph.add_edge("log", END)
    return graph.compile()


def route_task(task: str) -> RouterState:
    """Classify, route, call, and log one task. Returns the final state."""
    return build_graph().invoke({"task": task})
