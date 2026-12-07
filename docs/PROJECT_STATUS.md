# Project status — PantrySearch

Last updated: 2026-12-07 (evaluation metrics + blind judgment export on sample)

Status reflects **actual repository contents**, not planned features.

## Summary

`main` includes ranking + PantryPal UI on the sample corpus. Evaluation **metrics** and a **blind dual-system judgment export** are implemented and smoke-tested on `data/sample/`. No human labels yet; no weight tuning; no fake final-eval judgments.

## Branch tip (this session)

Local evaluation work is uncommitted pending approval (metrics, judgment export, tests, docs).

## Team responsibilities

| Person | Ownership | Code status |
|--------|-----------|-------------|
| Ethan | BM25, ingredient-aware, evaluation, `search()` | Rankers + UI wire-up on `main`; metrics + judgment export ready on sample |
| Andrew | Food.com + preprocessing → `recipes.jsonl` | Stub; exact-match / alias note documented |
| Momo | Streamlit frontend | PantryPal design on `main`, backend-wired |
| Issy | LaTeX report + presentation | Not in repo yet |
| Everyone | Human judgments + testing | Blind CSV export ready; fill `relevant` column next |

## What is implemented and working

- Shared contracts, sample JSONL corpus, loader, normalization, pantry staples
- BM25Okapi baseline (`ranking/bm25_ranker.py`, k1=1.5, b=0.75, reusable index)
- Ingredient-aware ranker (`ranking/ingredient_ranker.py`, weights 1.0 / 0.15)
- Shared `common/pantry_fit.py` (staple-aware coverage; zero-missing ⇒ 100%)
- `common.interfaces.search` dispatcher
- `tests/test_pantry_fit.py`
- `app/dev_ranker_demo.py` + `app/path_setup.py` (Ethan ranking demo)
- `app/streamlit_app.py` PantryPal UI calling shared `search()`
- Light plural/synonym aliases in `common.normalization`
- **Evaluation metrics** (`evaluation/metrics.py`): P@5, AP@10, MAP@10, avg coverage, avg missing
- **Blind judgment export** (`evaluation/judgment_export.py`): dual top-10 pool → dedupe → shuffle → CSV + meta JSON
- Unit tests: `tests/test_metrics.py`, `tests/test_judgment_export.py`
- Sample export smoke: `PYTHONPATH=. python -m evaluation.judgment_export` → `evaluation/output/` (gitignored)

## Manual ingredient-aware tests (2026-12-02, sample corpus)

Re-verified at session wrap. Top results (id, score, coverage, missing_count):

| Query pantry | Ingredient-aware top | BM25 top (for reference) |
|--------------|----------------------|---------------------------|
| pasta, tomato, garlic | sample_002 Tomato Pasta (0.683, cov 0.833, miss 1) | sample_002 (BM25 2.15) |
| chicken, rice, garlic | sample_001 Chicken Rice Bowl (0.414, cov 0.714, miss 2) | sample_007 Salmon (BM25 0.998) — `"chicken"` ≠ `"chicken breast"` |
| egg, spinach, cheese | sample_003 Veggie Omelette (0.707, cov 0.857, miss 1) | sample_003 (BM25 3.43) |
| chickpeas, cucumber, tomato | sample_008 Chickpea Salad (0.414, cov 0.714, miss 2) | sample_008 (BM25 3.58) |

Also checked: empty/unknown queries → `[]`; demo matched/missing display counts align with coverage; IA score formula matches `1.0×coverage − 0.15×missing`.

## Evaluation conventions (implemented)

- **P@k** denominator is always `k`, even if fewer than `k` results.
- **AP@k** uses Lec09-style `(1/R) Σ P(i)·rel(i)`; for final eval, `R` is the **pooled** relevant count from the judgment sheet for that query (not system-only hits).
- **MAP@10** = mean AP@10 over queries.
- Coverage / missing averages are **descriptive only** — not relevance labels.
- Dev vs test query files stay separate; tune weights on **dev** only after real labels exist.
- Judgment CSV has no algorithm / score columns; provenance lives in `*_meta.json` for analysts.

## What is partially implemented

- Preprocessing stubs for Andrew
- Judgment **collection** (export exists; team has not labeled yet)
- Metric **scoring harness** that joins filled judgments + per-method ranked lists (metrics funcs exist; end-to-end scorer not yet)

## What has not been started

- Food.com download / `data/processed/recipes.jsonl`
- Human judgment labeling (real 0/1 in the blind sheets)
- Weight tuning on **dev** (must not use held-out test)
- Report / presentation materials

## Known limitations

- Exact whole-ingredient matching only (`chicken` ≠ `chicken breast`)
- BM25 and IA can disagree on rank order on the tiny sample (expected; not eval)
- Full ~231k scale not tested; BM25 currently scores the full candidate list
- Streamlit may not hot-reload without Watchdog — restart demo after code changes
- Sample judgment pools are tiny (few recipes); real Food.com pools will be larger

## Next steps

1. Ethan personal E2E test of integrated PantryPal on sample data
2. Commit evaluation package after approval
3. Team labels blind `judgments_*_blind.csv` (dev first for any weight tuning)
4. Join filled labels → compute P@5 / MAP@10 per method; report descriptive coverage/missing
5. Re-run export on Andrew’s `data/processed/recipes.jsonl` when ready
6. Presentation prep (Dec 8)
