# Project status — PantrySearch

Last updated: 2026-12-07 (Food.com preprocess + eval scorer + UI corpus switch)

Status reflects **actual repository contents**, not planned features.

## Summary

`main` has ranking + PantryPal UI, Andrew’s Food.com preprocessing/normalization, evaluation metrics, blind judgment export, and a judgment **scorer** (charts + pooled-R metrics). Local `data/processed/recipes.jsonl` has **231,635** recipes. Human labels are **not** collected yet — do not invent them. Weights remain provisional (not tuned on test).

## Branch tip (this session)

Evaluation metrics committed; `origin/filteringdata` merged; frontend corpus switch + scorer + latency smoke follow (see git status if uncommitted).

## Team responsibilities

| Person | Ownership | Code status |
|--------|-----------|-------------|
| Ethan | BM25, ingredient-aware, evaluation, `search()` | Rankers + UI + metrics + export + scorer |
| Andrew | Food.com + preprocessing → `recipes.jsonl` | Implemented on `filteringdata` (merged); local JSONL generated |
| Momo | Streamlit frontend | PantryPal on `main`; now defaults to Food.com with sample toggle |
| Issy | LaTeX report + presentation | Not in repo yet |
| Everyone | Human judgments + testing | Blind CSV ready; **awaiting real labels** |

## What is implemented and working

- Shared contracts, sample JSONL, loader, normalization (expanded aliases), pantry staples
- BM25Okapi + ingredient-aware + `search()` (optional reused `bm25_index`)
- `common/pantry_fit.py`; `tests/test_pantry_fit.py`
- PantryPal UI: sidebar **Food.com (processed)** vs **Sample (development)**; cached BM25 index
- Preprocessing: `preprocessing/prepare_recipes.py` → `data/processed/recipes.jsonl`
- Evaluation: metrics, blind export, scorer + charts, latency smoke
- Tests: 16 pytest cases passing (`tests/`)

## Processed corpus verification (local, 2026-12-07)

| Check | Result |
|-------|--------|
| Source | `data/raw/RAW_recipes.csv` (from Downloads zip) |
| Recipes written | **231,635** (2 rows skipped) |
| Schema | All rows have `recipe_id`, `name`, `ingredients`, `instructions`, `minutes`, `tags` |
| Unique ingredients | **14,838** |
| Avg ingredients / recipe | ~9.13 |
| Top tokens | salt, butter, garlic, egg, onion, … (aliases visible: garlic cloves→garlic, etc.) |
| Norm spot checks | `Garlic Cloves`→`garlic`; `salt and pepper` splits; `chicken`≠`chicken breast` |

## Latency smoke (Food.com, 5 pantry queries, top_k=10)

| Step | Time |
|------|------|
| JSONL load | ~1.7 s |
| BM25 index build | ~4.6 s |
| BM25 query (mean) | ~3.6 s |
| Ingredient-aware query (mean) | ~4.9 s |

Sample corpus remains essentially instant. Full-corpus queries are multi-second — acceptable for offline eval, sluggish for live demo unless index is warm (UI caches BM25).

## Ranking smoke observations (not human eval)

On Food.com, **ingredient-aware** often surfaces near-perfect coverage on very short recipes (e.g. single-ingredient garlic / tomato paste) before fuller meals. **BM25** tends to prefer recipes that mention more query terms. This motivates human judgments (D16) and is a report-worthy qualitative finding — **not** a reason to invent labels or tune on test.

## Evaluation conventions

- P@k denominator always `k`; AP uses **pooled R** from the dual-system sheet
- Dev vs test exports stay separate; tune weights on **dev** only after real labels
- Scorer refuses empty `relevant` cells (`evaluation/score_judgments.py`)
- Synthetic fixtures in unit tests only — not final-eval claims

## What has not been started / blockers for human eval

1. **Human labeling** of `judgments_{dev,test}_blind.csv` (must use Food.com export, not sample-only pools, for reported numbers)
2. Weight tuning on **dev** after labels exist
3. Report / presentation materials
4. UX: ~3–6 s queries on full corpus; IA bias toward tiny high-coverage recipes
5. Exact-match limitation remains (`chicken` ≠ `chicken breast`) despite aliases

## Next steps

1. Export judgment sheets against **processed** Food.com (not only sample)
2. Team fills blind CSVs (binary relevance)
3. Run `python -m evaluation.score_judgments --split dev` (then test for final numbers)
4. Optional: discuss IA score tie-breaks / minimum recipe size on **dev** only
5. Presentation (Dec 8) / report (Dec 10)
