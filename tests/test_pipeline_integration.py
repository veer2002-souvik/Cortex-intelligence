"""
Integration test: Stage 1 -> Stage 2.

Unit tests prove each function is correct in isolation. This proves
they actually fit together — the exact kind of mismatch (output
shape from one function not matching what the next expects) that
caused problems before.
"""

from app.nlp import extract_entities
from app.ambiguity import check_actionable


def test_complete_query_is_actionable_end_to_end():
    entities = extract_entities("Show Email campaigns with ROI from last 30 days")
    result = check_actionable(entities)
    assert result["is_actionable"] is True


def test_incomplete_query_asks_for_metric_end_to_end():
    entities = extract_entities("Show Email campaigns from last week")
    result = check_actionable(entities)
    assert result["is_actionable"] is False
    assert result["missing_dimensions"] == ["metric"]


def test_vague_query_asks_for_everything_end_to_end():
    entities = extract_entities("How are we doing?")
    result = check_actionable(entities)
    assert result["is_actionable"] is False
    assert result["missing_dimensions"] == ["channels", "timeframe", "metric"]
