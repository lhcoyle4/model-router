"""Command line: route one task, or show the usage/cost summary."""

from __future__ import annotations

import argparse
import json

from model_router.graph import route_task
from model_router.usage_log import read_log, summarize


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="model-router")
    sub = parser.add_subparsers(dest="command", required=True)

    route = sub.add_parser("route", help="Classify, route, and run one task")
    route.add_argument("task", help="Task description")

    sub.add_parser("usage", help="Summarize the usage and cost log")

    args = parser.parse_args(argv)

    if args.command == "route":
        state = route_task(args.task)
        print(f"lane:  {state['lane']}")
        print(f"model: {state['model']}{' (mock)' if state['mock'] else ''}")
        print(f"tokens: {state['prompt_tokens']} in / {state['completion_tokens']} out")
        print(f"cost:  ${state['cost_usd']:.6f}")
        print()
        print(state["response"])
        return 0

    if args.command == "usage":
        print(json.dumps(summarize(read_log()), indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
