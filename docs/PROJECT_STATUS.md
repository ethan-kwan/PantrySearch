# Project status — PantrySearch

Last updated: 2026-12-02 (end of ranking implementation session)

Status reflects **actual repository contents**, not planned features.

## Summary

`feature/ranking` now has a working BM25 baseline, ingredient-aware ranker, shared pantry-fit helpers, unified `search()`, sample-corpus Streamlit **dev demo**, and course-context docs. Official frontend (`app/streamlit_app.py`) is unchanged for Momo. Evaluation metrics, Food.com preprocessing, and human judgments are **not** started.

Synthetic / manual ranking checks are for integration only — **not** claims that either method is better.

## Branch tip (this session)

Remote/local `feature/ranking` includes ranking work through demo UI polish. See git log on the branch for commits from course context → BM25 → ingredient-aware/`search()` → demo path fix → demo display.

## Team responsibilities

| Person | Ownership | Code status |
|--------|-----------|-------------|
| Ethan | BM25, ingredient-aware, evaluation, `search()` | Rankers + `search()` + demo done on `feature/ranking`; metrics not started |
| Andrew | Food.com + preprocessing → `recipes.jsonl` | Stub; exact-match / alias note documented |
| Momo | Streamlit frontend | Official shell unchanged; can reuse `search()` + `path_setup` later |
| Issy | LaTeX report + presentation | Not in repo yet |
| Everyone | Human judgments + testing | Query templates in `data/sample/` |

## What is implemented and working

- Shared contracts, sample JSONL corpus, loader, normalization, pantry staples
- BM25Okapi baseline (`ranking/bm25_ranker.py`, k1=1.5, b=0.75, reusable index)
- Ingredient-aware ranker (`ranking/ingredient_ranker.py`, weights 1.0 / 0.15)
- Shared `common/pantry_fit.py` (staple-aware coverage; zero-missing ⇒ 100%)
- `common.interfaces.search` dispatcher
- `tests/test_pantry_fit.py`
- `app/dev_ranker_demo.py` + `app/path_setup.py` (interactive sample demo)
- `docs/COURSE_CONTEXT.md` and decision log updates

## Manual ingredient-aware tests (2026-12-02, sample corpus)

Re-verified at session wrap. Top results (id, score, coverage, missing_count):

| Query pantry | Ingredient-aware top | BM25 top (for reference) |
|--------------|----------------------|---------------------------|
| pasta, tomato, garlic | sample_002 Tomato Pasta (0.683, cov 0.833, miss 1) | sample_002 (BM25 2.15) |
| chicken, rice, garlic | sample_001 Chicken Rice Bowl (0.414, cov 0.714, miss 2) | sample_007 Salmon (BM25 0.998) — `"chicken"` ≠ `"chicken breast"` |
| egg, spinach, cheese | sample_003 Veggie Omelette (0.707, cov 0.857, miss 1) | sample_003 (BM25 3.43) |
| chickpeas, cucumber, tomato | sample_008 Chickpea Salad (0.414, cov 0.714, miss 2) | sample_008 (BM25 3.58) |

Also checked: empty/unknown queries → `[]`; demo matched/missing display counts align with coverage; IA score formula matches `1.0×coverage − 0.15×missing`.

## What is partially implemented

- Official Streamlit app (`app/streamlit_app.py`) — placeholder only
- Evaluation metric stubs in `evaluation/metrics.py`
- Preprocessing stubs for Andrew

## What has not been started

- Food.com download / `data/processed/recipes.jsonl`
- P@5 / AP / MAP implementations and experiment harness
- Human judgment collection
- Weight tuning on **dev** (must not use held-out test)
- Ingredient aliasing in shared normalization
- Report / presentation materials

## Known limitations

- Exact whole-ingredient matching only (`chicken` ≠ `chicken breast`)
- BM25 and IA can disagree on rank order on the tiny sample (expected; not eval)
- Full ~231k scale not tested; BM25 currently scores the full candidate list
- Streamlit may not hot-reload without Watchdog — restart demo after code changes
- Dev demo is temporary; not the product UI

## Next steps (next session)

1. Review BM25 behavior vs ingredient-aware on sample (and any new queries)
2. Begin evaluation metrics: Precision@5, AP, MAP from course formulas
3. Keep using human judgments for primary IR metrics (no coverage-as-qrels)
4. Andrew: preprocessing / alias discussion in parallel
5. Momo: official UI when ready (coordinate on `path_setup`)
