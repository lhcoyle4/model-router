"""Eval harness: 20 fixed tasks with expected routing decisions.

Runs every task through the full graph (classify -> route -> call -> log),
so a proof run also exercises the usage and cost log. In mock mode (the
default with no provider keys) this costs nothing.

Usage: python evals/run_eval.py
Exit code 0 when every task routes to its expected lane, 1 otherwise.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from model_router.graph import route_task  # noqa: E402
from model_router.usage_log import read_log, summarize  # noqa: E402

TASKS_PATH = Path(__file__).resolve().parent / "tasks.json"


def main() -> int:
    tasks = json.loads(TASKS_PATH.read_text(encoding="utf-8"))
    assert len(tasks) == 20, f"expected exactly 20 eval tasks, found {len(tasks)}"

    passed = 0
    for item in tasks:
        state = route_task(item["task"])
        ok = state["lane"] == item["expected_lane"]
        passed += ok
        print(
            f"{'PASS' if ok else 'FAIL'}  #{item['id']:>2}  "
            f"expected={item['expected_lane']:<12} got={state['lane']:<12} "
            f"model={state['model']}{' (mock)' if state['mock'] else ''}  "
            f"cost=${state['cost_usd']:.6f}"
        )

    print()
    print(f"routing: {passed}/20 correct")
    print(f"usage log: {json.dumps(summarize(read_log()))}")
    return 0 if passed == 20 else 1


if __name__ == "__main__":
    raise SystemExit(main())
