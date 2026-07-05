"""
Tests for Stage 1: NLP entity extraction.

Rule: every atomic function gets tests before we move to the next
function. That is the whole point of rebuilding this way.
"""

from app.nlp import extract_entities


def test_happy_path_all_entities_present():
    result = extract_entities("Show Email campaigns with ROI from last 30 days")
    assert result["status"] == "success"
    assert "Email" in result["channels"]
    assert result["metric"] == "ROI"
    assert result["timeframe"] == "last_30_days"


def test_missing_metric():
    result = extract_entities("Show Email campaigns from last week")
    assert result["status"] == "success"
    assert result["metric"] is None
    assert result["timeframe"] == "last_7_days"


def test_missing_everything():
    result = extract_entities("How are we doing?")
    assert result["status"] == "success"
    assert result["channels"] == []
    assert result["metric"] is None
    assert result["timeframe"] is None


def test_empty_query_returns_error():
    result = extract_entities("")
    assert result["status"] == "error"


def test_non_string_input_returns_error():
    result = extract_entities(12345)
    assert result["status"] == "error"


def test_all_channels_keyword():
    result = extract_entities("Show revenue across all channels last month")
    assert result["channels"] == ["All"]
    assert result["metric"] == "Revenue"
    assert result["timeframe"] == "last_30_days"
