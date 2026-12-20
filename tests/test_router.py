import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from model_router.classify import classify_task
from model_router.config import estimate_cost_usd, get_lane


def test_classify_lanes():
    assert classify_task("Write a Python function and a unit test")[0] == "coding"
    assert classify_task("Research the literature, with sources")[0] == "research"
    assert classify_task("Review and critique this draft")[0] == "review"
    assert classify_task("Summarize this entire codebase")[0] == "long_context"
    assert classify_task("Classify each of thousands of rows")[0] == "volume"
    assert classify_task("Tell me a joke about otters")[0] == "general"


def test_cost_estimate():
    lane = get_lane("coding")
    assert estimate_cost_usd(lane, 1_000_000, 0) == lane.input_price_per_mtok
