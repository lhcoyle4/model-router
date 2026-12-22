"""Config-driven routing table.

Updated Dec 22, 2026: Anthropic lanes moved to Claude Sonnet 5.6
(same $2/$10 pricing; config had stale $3/$15) with effort pinned to
"high" explicitly, since 5.6 defaults to medium where 5.5 defaulted high.
Previously updated Dec 20, 2026 from live verification (first routed task: the
router improving itself, coding lane = Claude Sonnet 5.5): retired models
replaced, per-lane fallback_model added after Gemini 3.5 Flash 503s in the
live eval, and a free local lane (Ollama Qwen on Lemur) added.


Lanes come from the December 9, 2026 v1 scope (coding, research, review,
long-context, volume) plus a general fallback. Models are swapped by
configuration, not code: set MODEL_ROUTER_MODEL_<LANE> in the environment
to override any lane's model. Prices are USD per 1M tokens and are only
used to estimate cost in the usage log when a provider does not report
one; update them as pricing changes.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Lane:
    name: str
    model: str
    input_price_per_mtok: float
    output_price_per_mtok: float
    description: str
    fallback_model: str = ""
    # Explicit reasoning effort (e.g. "high"); "" = provider default.
    # Sonnet 5.6 defaults to medium where 5.5 defaulted high, so the
    # Anthropic lanes pin "high" to keep behavior unchanged (Dec 22, 2026).
    effort: str = ""


DEFAULT_LANES: dict[str, Lane] = {
    "coding": Lane(
        name="coding",
        model="anthropic/claude-sonnet-5-6",
        input_price_per_mtok=2.00,
        output_price_per_mtok=10.00,
        description="Write, debug, or refactor code",
        fallback_model="openai/gpt-4.1-mini",
        effort="high",
    ),
    "research": Lane(
        name="research",
        model="gemini/gemini-3.5-flash",
        input_price_per_mtok=1.25,
        output_price_per_mtok=10.00,
        description="Investigate a question across sources",
        fallback_model="gemini/gemini-3.5-flash-lite",
    ),
    "review": Lane(
        name="review",
        model="anthropic/claude-sonnet-5-6",
        input_price_per_mtok=2.00,
        output_price_per_mtok=10.00,
        description="Critique, audit, or check existing work",
        fallback_model="openai/gpt-4.1-mini",
        effort="high",
    ),
    "long_context": Lane(
        name="long_context",
        model="gemini/gemini-3.5-flash",
        input_price_per_mtok=1.25,
        output_price_per_mtok=10.00,
        description="Work over very large inputs",
        fallback_model="gemini/gemini-3.5-flash-lite",
    ),
    "volume": Lane(
        name="volume",
        model="openai/gpt-4.1-mini",
        input_price_per_mtok=0.25,
        output_price_per_mtok=2.00,
        description="Many small, cheap, repeatable calls",
        fallback_model="gemini/gemini-3.5-flash-lite",
    ),
    "general": Lane(
        name="general",
        model="anthropic/claude-sonnet-5-6",
        input_price_per_mtok=2.00,
        output_price_per_mtok=10.00,
        description="Fallback for anything unclassified",
        fallback_model="gemini/gemini-3.5-flash-lite",
        effort="high",
    ),
    "local": Lane(
        name="local",
        model="ollama/qwen3",  # exact tag TBD from Lemur's `ollama list`
        input_price_per_mtok=0.0,
        output_price_per_mtok=0.0,
        description="Free local model on Lemur via Ollama; drafts, bulk, private work",
        fallback_model="gemini/gemini-3.5-flash-lite",
    ),
}


def get_lane(name: str) -> Lane:
    lane = DEFAULT_LANES.get(name, DEFAULT_LANES["general"])
    override = os.environ.get(f"MODEL_ROUTER_MODEL_{lane.name.upper()}")
    if override:
        return Lane(
            name=lane.name,
            model=override,
            input_price_per_mtok=lane.input_price_per_mtok,
            output_price_per_mtok=lane.output_price_per_mtok,
            description=lane.description,
            fallback_model=lane.fallback_model,
            effort=lane.effort,
        )
    return lane


def estimate_cost_usd(lane: Lane, prompt_tokens: int, completion_tokens: int) -> float:
    return (
        prompt_tokens * lane.input_price_per_mtok
        + completion_tokens * lane.output_price_per_mtok
    ) / 1_000_000
