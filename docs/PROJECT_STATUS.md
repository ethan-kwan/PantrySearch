# Project status — PantrySearch

Last updated: 2026-12-02 (dev demo UI finalized for today)

Status reflects **actual repository contents**, not planned features.

## Summary

- `feature/ranking` on remote includes course context + BM25 (`baffa15`).
- Ingredient-aware ranker, shared pantry-fit (staple-aware coverage), `search()` dispatcher, pantry-fit tests, and `app/dev_ranker_demo.py` are prepared for commit.
- Momo's `app/streamlit_app.py` left as the official frontend shell; use the separate dev demo for local ranking checks.
- Preprocessing, evaluation metrics, and Food.com data remain unfinished.
- Synthetic side-by-side runs are for integration checks only — **not** evidence that either method is better.

## Team responsibilities

| Person | Ownership | Code status |
|--------|-----------|-------------|
| Ethan | BM25, ingredient-aware ranking, evaluation, `search()` | BM25 on remote; ingredient-aware + `search()` + pantry_fit fix pending this push |
| Andrew | Food.com dataset + preprocessing → `recipes.jsonl` | Stub; note exact-match / alias coordination in preprocessing docs |
| Momo | Streamlit frontend | UI shell; can call `search()` once merged |
| Issy | LaTeX report + presentation | Not in repo yet |
| Everyone | Human relevance judgments + testing | Query templates in `data/sample/` |

## What is implemented and working

- Foundation + sample corpus + shared loader/normalization
- BM25Okapi baseline (committed on `feature/ranking`)
- Shared pantry-fit helper (`common/pantry_fit.py`) with staple-aware coverage
- Ingredient-aware ranking (provisional weights 1.0 / 0.15)
- `common.interfaces.search` dispatcher
- `tests/test_pantry_fit.py` (zero-missing ⇒ 100% coverage)
- Temporary `app/dev_ranker_demo.py` for interactive sample-corpus ranking
  (matched/missing lists with staple `*` + red missing; coverage/score formulas)
- `app/path_setup.py` so Streamlit can `import common` (demo uses it; Momo’s app not modified yet)
- Course context docs

## What is partially implemented

- Official Streamlit shell (`app/streamlit_app.py`, Momo) — still a placeholder layout
- Evaluation metric stubs only
- Preprocessing stubs only

## What has not been started

- Food.com download / real `data/processed/recipes.jsonl`
- Human judgment collection
- Metric implementations / experiment scripts
- Weight tuning on **dev** judgments (not started; must not use test set)
- Report/presentation materials
- Ingredient aliasing (Andrew + shared normalization)

## Blockers / risks

- Exact whole-ingredient matching (`chicken` ≠ `chicken breast`)
- No real corpus yet
- Human qrels still needed for P@5 / MAP@10
- Deadlines: presentation Dec 8, report Dec 10

## Next steps

1. Ethan: evaluation metrics (P@5/AP/MAP) + experiment harness on sample/dev (not started)
2. Andrew: Food.com preprocessing; discuss aliases with team
3. Momo: evolve official Streamlit app (leave `dev_ranker_demo.py` as Ethan-only helper)
4. Everyone: label judgments on dev then test
5. Issy: slides/report outline
