"""
Stage 3: Query Conversion

Turns actionable entities (Stage 1 output, confirmed by Stage 2) into
a SQL query.

Template-based for v1 — no LLM. The entities are structured and
finite (channel, timeframe, metric), so plain string building maps
them onto a WHERE clause and a metric expression exactly, with zero
risk of a hallucinated column name. This proves the database side of
the pipeline works before an LLM enters the picture.
"""

# Maps a canonical metric name (from Stage 1) to the SQL expression
# that computes or selects it.
METRIC_EXPRESSIONS = {
    "Revenue": "SUM(revenue) AS revenue",
    "Spend": "SUM(spend) AS spend",
    "Clicks": "SUM(clicks) AS clicks",
    "Impressions": "SUM(impressions) AS impressions",
    "Conversions": "SUM(conversions) AS conversions",
    "CTR": "ROUND(SUM(clicks) * 100.0 / NULLIF(SUM(impressions), 0), 2) AS ctr",
    "ROI": "ROUND((SUM(revenue) - SUM(spend)) * 100.0 / NULLIF(SUM(spend), 0), 2) AS roi",
    "ROAS": "ROUND(SUM(revenue) * 1.0 / NULLIF(SUM(spend), 0), 2) AS roas",
}

# Maps a Stage 1 timeframe token to a lookback window in days.
# "all_time" and anything unrecognised simply skip the date filter.
TIMEFRAME_TO_DAYS = {
    "last_7_days": 7,
    "last_30_days": 30,
    "last_90_days": 90,
}


def build_sql(entities: dict) -> dict:
    """
    Single entry point for Stage 3.

    Expects the dict shape produced by Stage 1. Assumes Stage 2
    already confirmed is_actionable — this function does not
    re-check ambiguity, it only builds SQL from what it's given.
    """
    metric = entities.get("metric")
    channels = entities.get("channels") or []
    timeframe = entities.get("timeframe")

    if metric not in METRIC_EXPRESSIONS:
        return {
            "status": "error",
            "message": f"Unknown or missing metric: {metric!r}",
        }

    select_clause = f"SELECT channel, {METRIC_EXPRESSIONS[metric]}"
    from_clause = "FROM campaigns"

    conditions = []

    if channels and "All" not in channels:
        placeholders = ", ".join(f"'{c}'" for c in channels)
        conditions.append(f"channel IN ({placeholders})")

    days = TIMEFRAME_TO_DAYS.get(timeframe)
    if days is not None:
        conditions.append(f"created_at >= date('now', '-{days} days')")

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    group_by = "GROUP BY channel"

    sql = " ".join(
        part for part in [select_clause, from_clause, where_clause, group_by] if part
    )

    return {
        "status": "success",
        "sql": sql,
        "metric": metric,
    }