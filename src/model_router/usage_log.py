"""Per-run usage and cost log (append-only JSON Lines)."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_LOG_PATH = Path(os.environ.get("MODEL_ROUTER_USAGE_LOG", "usage_log.jsonl"))


def log_call(
    *,
    task: str,
    lane: str,
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
    cost_usd: float,
    mock: bool,
    path: Path | None = None,
) -> dict:
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "task": task,
        "lane": lane,
        "model": model,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
        "cost_usd": round(cost_usd, 6),
        "mock": mock,
    }
    log_path = path or DEFAULT_LOG_PATH
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
    return entry


def read_log(path: Path | None = None) -> list[dict]:
    log_path = path or DEFAULT_LOG_PATH
    if not log_path.exists():
        return []
    return [
        json.loads(line)
        for line in log_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def summarize(entries: list[dict]) -> dict:
    return {
        "calls": len(entries),
        "total_tokens": sum(e["total_tokens"] for e in entries),
        "total_cost_usd": round(sum(e["cost_usd"] for e in entries), 6),
        "mock_calls": sum(1 for e in entries if e["mock"]),
    }
