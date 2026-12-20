# Model Router

A LangGraph state-machine orchestrator that routes tasks to the right AI model.

Given a task description, Model Router classifies it (coding, research, review, long-context, or volume work) and routes it to the model best suited to that category, using a routing table based on current model-consensus research. LiteLLM acts as the single gateway so models can be swapped by configuration rather than code changes.

## Status

v1 scaffold ready to run — first portfolio project, Spring 2027.

## Scope (v1)

- LangGraph state machine for task classification and routing
- LiteLLM gateway with a config-driven routing table
- Eval harness: 20 fixed sample tasks with expected routing decisions
- Per-run usage and cost log

## Quick start

Requires Python 3.11 or newer. Dependencies are pinned
(`langgraph==1.3.0`, `litellm==1.113.1`).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -e .

# Route one task (mock mode until you add a provider key — see below)
model-router route "Write a Python function that debounces a callback"

# Run the 20-task eval harness
python evals/run_eval.py

# Summarize the usage and cost log
model-router usage
```

## Mock mode and live calls

With no provider keys set, Model Router runs in **mock mode**: routing,
the eval harness, and the usage/cost log all work with deterministic fake
completions and zero spend. To make live calls, copy `.env.example` to
`.env`, fill in the provider keys you use, and load them into your
environment. Keys live only in `.env` (git-ignored) — never commit them.

Force a mode with `MODEL_ROUTER_MOCK=1` (always mock) or
`MODEL_ROUTER_MOCK=0` (always live).

## Routing table

Lanes and their default models live in `src/model_router/config.py`.
Override any lane's model without touching code:

```bash
MODEL_ROUTER_MODEL_CODING=anthropic/claude-sonnet-4-5 model-router route "..."
```

## Usage and cost log

Every routed call appends one JSON line to `usage_log.jsonl`
(override with `MODEL_ROUTER_USAGE_LOG`): timestamp, task, lane, model,
token counts, estimated cost in USD, and whether the call was mock.
