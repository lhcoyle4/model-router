"""LiteLLM gateway: one call path for every provider.

Mock mode is the default when no provider key is present (or when
MODEL_ROUTER_MOCK=1): completions are deterministic fakes with estimated
token counts, so routing, the eval harness, and the usage/cost log can be
exercised end to end with zero spend. Set a provider key in .env (see
.env.example) to make live calls through LiteLLM.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from model_router.config import Lane, estimate_cost_usd

PROVIDER_KEYS = ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY")


@dataclass
class Completion:
    text: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    cost_usd: float
    mock: bool


def mock_mode() -> bool:
    if os.environ.get("MODEL_ROUTER_MOCK") == "1":
        return True
    if os.environ.get("MODEL_ROUTER_MOCK") == "0":
        return False
    return not any(os.environ.get(key) for key in PROVIDER_KEYS)


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def complete(lane: Lane, task: str) -> Completion:
    if mock_mode():
        text = f"[mock:{lane.name}] Routed to {lane.model}. Task received: {task}"
        prompt_tokens = _estimate_tokens(task)
        completion_tokens = _estimate_tokens(text)
        return Completion(
            text=text,
            model=lane.model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            cost_usd=estimate_cost_usd(lane, prompt_tokens, completion_tokens),
            mock=True,
        )

    import litellm  # imported lazily so mock mode needs no provider setup

    kwargs = {}
    if lane.effort and lane.model.startswith("anthropic/"):
        # LiteLLM maps reasoning_effort -> Anthropic output_config.effort.
        # Gated to Anthropic models so a lane-model override to another
        # provider never receives a parameter it may reject.
        kwargs["reasoning_effort"] = lane.effort
    response = litellm.completion(
        model=lane.model,
        messages=[{"role": "user", "content": task}],
        **kwargs,
    )
    usage = response.usage
    prompt_tokens = usage.prompt_tokens
    completion_tokens = usage.completion_tokens
    try:
        cost = litellm.completion_cost(completion_response=response)
    except Exception:
        cost = estimate_cost_usd(lane, prompt_tokens, completion_tokens)
    return Completion(
        text=response.choices[0].message.content or "",
        model=lane.model,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        cost_usd=cost,
        mock=False,
    )
