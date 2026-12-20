"""Task classification.

v1 uses transparent keyword scoring so routing decisions are explainable
and the eval harness can pin expected lanes. A model-based classifier can
replace this later behind the same interface.
"""

from __future__ import annotations

import re

LANE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "coding": (
        "code", "function", "bug", "debug", "refactor", "implement",
        "script", "compile", "unit test", "api endpoint", "regex",
        "python", "javascript", "typescript", "rust", "sql query",
    ),
    "research": (
        "research", "investigate", "compare", "survey of", "literature",
        "what is known", "evidence", "sources", "state of the art",
        "benchmark results", "find out",
    ),
    "review": (
        "review", "critique", "audit", "check this", "proofread",
        "evaluate this", "feedback on", "look over", "assess",
    ),
    "long_context": (
        "entire codebase", "whole book", "full transcript", "long document",
        "100k tokens", "million tokens", "all of these files",
        "complete archive", "entire repository",
    ),
    "volume": (
        "classify each", "label all", "batch", "thousands of",
        "every row", "bulk", "one by one", "tag each", "for each of", "survey responses",
    ),
}


def classify_task(task: str) -> tuple[str, dict[str, int]]:
    """Return (lane, per-lane scores). Ties break toward the earlier lane
    in LANE_KEYWORDS order; no hits falls back to 'general'."""
    text = task.lower()
    scores: dict[str, int] = {}
    for lane, keywords in LANE_KEYWORDS.items():
        scores[lane] = sum(
            len(re.findall(rf"\b{re.escape(kw)}\b", text)) for kw in keywords
        )
    best_lane = max(scores, key=lambda lane: scores[lane])
    if scores[best_lane] == 0:
        return "general", scores
    return best_lane, scores
