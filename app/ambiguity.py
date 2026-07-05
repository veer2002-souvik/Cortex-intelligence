"""
Stage 2: Ambiguity Detection

Given the entities Stage 1 extracted, decides whether there's enough
to act on. If not, drafts a follow-up question.

Still rule-based, still zero LLM/network calls. This stage's job
right now is to prove the "ask vs act" branch works correctly before
we make the judgment itself smarter with an LLM.

Extension point (not built yet): required dimensions will eventually
vary by role — e.g. sales likely doesn't care about "channel" the
way marketing does. For now this is hardcoded to the marketing shape
that Stage 1 produces.
"""

FOLLOW_UP_TEMPLATES = {
    "channels": "Which channel(s) are you interested in \u2014 Email, WhatsApp, Social, Search, or all of them?",
    "timeframe": "What time period should I look at \u2014 last 7 days, last 30 days, or something else?",
    "metric": "Which metric matters most here \u2014 Revenue, ROI, CTR, or Conversions?",
}

REQUIRED_DIMENSIONS = ["channels", "timeframe", "metric"]


def check_actionable(entities: dict) -> dict:
    """
    Single entry point for Stage 2.

    Expects the dict shape produced by Stage 1's extract_entities().
    """
    if entities.get("status") != "success":
        return {
            "status": "error",
            "message": "check_actionable requires a successful Stage 1 result",
        }

    missing = [dim for dim in REQUIRED_DIMENSIONS if not entities.get(dim)]
    is_actionable = len(missing) == 0

    if is_actionable:
        return {
            "status": "success",
            "is_actionable": True,
            "missing_dimensions": [],
            "follow_up_question": None,
        }

    questions = [FOLLOW_UP_TEMPLATES[dim] for dim in missing]
    if len(questions) == 1:
        combined = questions[0]
    else:
        combined = "A couple of quick things first:\n" + "\n".join(
            f"{i + 1}. {q}" for i, q in enumerate(questions)
        )

    return {
        "status": "success",
        "is_actionable": False,
        "missing_dimensions": missing,
        "follow_up_question": combined,
    }
