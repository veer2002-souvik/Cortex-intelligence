# Cortex Intelligence — v2 rebuild

Rebuilding from scratch with a walking-skeleton approach: every pipeline
stage starts as plain, deterministic Python (no LLM, no network calls),
proven with tests, before it gets upgraded to use an LLM.

## Status

| Stage | What it does | Status |
|---|---|---|
| 1. NLP extraction | Pulls channel/timeframe/metric out of a query | Done — `app/nlp.py` |
| 2. Ambiguity check | Decides if there's enough to act on, drafts follow-up | Done — `app/ambiguity.py` |
| 3. Query conversion | Turns entities into SQL | Not started |
| 4. Data retrieval | Runs the query against a database | Not started |
| 5. Analysis engines | Derivative / Assistive / Predictive / Descriptive | Not started |
| 6. Response generation | Turns results into a narrative | Not started |

Role-based access (Sales vs Marketing) and the campaign-generation
RAG loop are deliberately deferred until the analyze path above works
end to end for one role (marketing).

## Running tests

    pip install -r requirements.txt
    python -m pytest tests/ -v

## Rules for this rebuild

- Every function gets a test before the next function gets written.
- No LLM call anywhere until the deterministic version of that stage
  is proven and tested.
- No file gets created unless it backs something actively being built
  right now — no placeholder folders, no speculative scaffolding.
