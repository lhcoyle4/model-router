# Model Router

A LangGraph state-machine orchestrator that routes tasks to the right AI model.

Given a task description, Model Router classifies it (coding, research, review, long-context, or volume work) and routes it to the model best suited to that category, using a routing table based on current model-consensus research. LiteLLM acts as the single gateway so models can be swapped by configuration rather than code changes.

## Status

Work in progress — first portfolio project, Spring 2027.

## Planned scope (v1)

- LangGraph state machine for task classification and routing
- LiteLLM gateway with a config-driven routing table
- Eval harness: 20 fixed sample tasks with expected routing decisions
- Per-run usage and cost log
