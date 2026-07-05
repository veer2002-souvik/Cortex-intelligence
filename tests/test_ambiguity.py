"""
Tests for Stage 2: ambiguity detection.
"""

from app.ambiguity import check_actionable, FOLLOW_UP_TEMPLATES


def make_entities(channels=None, timeframe=None, metric=None):
    return {
        "status": "success",
        "channels": channels or [],
        "timeframe": timeframe,
        "metric": metric,
    }


def test_all_dimensions_present_is_actionable():
    entities = make_entities(channels=["Email"], timeframe="last_30_days", metric="ROI")
    result = check_actionable(entities)
    assert result["is_actionable"] is True
    assert result["missing_dimensions"] == []
    assert result["follow_up_question"] is None


def test_missing_metric_only():
    entities = make_entities(channels=["Email"], timeframe="last_30_days", metric=None)
    result = check_actionable(entities)
    assert result["is_actionable"] is False
    assert result["missing_dimensions"] == ["metric"]
    assert result["follow_up_question"] == FOLLOW_UP_TEMPLATES["metric"]


def test_missing_everything_combines_into_one_question():
    entities = make_entities()
    result = check_actionable(entities)
    assert result["is_actionable"] is False
    assert result["missing_dimensions"] == ["channels", "timeframe", "metric"]
    assert "1." in result["follow_up_question"]
    assert "2." in result["follow_up_question"]
    assert "3." in result["follow_up_question"]


def test_missing_two_dimensions():
    entities = make_entities(channels=["Email"])
    result = check_actionable(entities)
    assert result["is_actionable"] is False
    assert set(result["missing_dimensions"]) == {"timeframe", "metric"}


def test_upstream_error_is_propagated():
    entities = {"status": "error", "message": "bad input"}
    result = check_actionable(entities)
    assert result["status"] == "error"
