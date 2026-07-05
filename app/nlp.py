"""
Stage 1: NLP Preprocessing

Extracts structured entities (channel, timeframe, metric) from a
natural language query.

Deliberately rule-based for v1 — no LLM, no network call:
- Deterministic, instantly testable, zero moving parts to debug
- Output shape stays the same when we later swap this for an
  LLM-based extractor, so nothing downstream has to change
"""

import re
from typing import List, Optional


CHANNELS = ["Email", "WhatsApp", "Social", "Search", "SMS"]

METRIC_KEYWORDS = {
    "roi": "ROI",
    "roas": "ROAS",
    "revenue": "Revenue",
    "spend": "Spend",
    "ctr": "CTR",
    "click": "Clicks",
    "impression": "Impressions",
    "conversion": "Conversions",
}

TIMEFRAME_PATTERNS = [
    (r"\blast (\d+) days?\b", lambda m: f"last_{m.group(1)}_days"),
    (r"\blast week\b", lambda m: "last_7_days"),
    (r"\blast month\b", lambda m: "last_30_days"),
    (r"\blast quarter\b", lambda m: "last_90_days"),
    (r"\blifetime\b|\ball time\b", lambda m: "all_time"),
]


def extract_channels(query: str) -> List[str]:
    q = query.lower()
    if "all channel" in q:
        return ["All"]
    return [c for c in CHANNELS if c.lower() in q]


def extract_metric(query: str) -> Optional[str]:
    q = query.lower()
    for keyword, canonical in METRIC_KEYWORDS.items():
        if keyword in q:
            return canonical
    return None


def extract_timeframe(query: str) -> Optional[str]:
    q = query.lower()
    for pattern, resolver in TIMEFRAME_PATTERNS:
        match = re.search(pattern, q)
        if match:
            return resolver(match)
    return None


def extract_entities(query: str) -> dict:
    """
    Single entry point for Stage 1.

    Returns a plain dict with no framework-specific types, so this
    function has zero dependency on FastAPI, a database, or an LLM.
    That is what makes it trivial to unit test.
    """
    if not isinstance(query, str) or not query.strip():
        return {
            "status": "error",
            "message": "Query must be a non-empty string",
        }

    return {
        "status": "success",
        "original_query": query,
        "channels": extract_channels(query),
        "timeframe": extract_timeframe(query),
        "metric": extract_metric(query),
    }
