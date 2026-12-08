# Project status — PantrySearch

Last updated: 2026-12-08 (development closeout for Dec 8 presentation)

## Summary

PantrySearch is **presentation-ready**. The integrated system runs over Food.com (**231,635** recipes), exposes BM25 vs ingredient-aware ranking in the PantryPal Streamlit UI, and has a completed **development-only** human evaluation. Held-out **test** evaluation was **not** completed (time). Ranking **score formulas** are frozen at the D32 weights; post-eval work was limited to demo latency / UI (D33) without changing those formulas.

**Final IA weights:** `coverage_weight=1.0`, `missing_penalty=0.15`.

**Remote:** https://github.com/ethan-kwan/PantrySearch (renamed from `info376`; old URL redirects).

## Development results (NOT test)

| Method | P@5 | MAP@10 | Avg coverage | Avg missing |
|--------|----:|-------:|-------------:|------------:|
| BM25 | **0.640** | **0.634** | 0.585 | 3.24 |
| Ingredient-aware (mp=0.15) | 0.080 | 0.021 | 1.000 | 0.00 |

Package: `evaluation/results/dev/` (metrics JSON, labeled judgments, ranking examples, presentation charts).

IA penalties `{0.05, 0.15, 0.30}` **tied** on human P@5/MAP@10 (coverage-dominated trivial hits).

## What’s implemented (shipped)

- Food.com preprocessing → `data/processed/recipes.jsonl` (Andrew)
- Shared normalization / staples / `pantry_fit` + unified `search()`
- BM25Okapi baseline (`k1=1.5`, `b=0.75`) and ingredient-aware ranker
- Inverted corpus index + Streamlit caching for live demo speed (scores unchanged; D33)
- PantryPal UI: pantry editor, method toggle, Food.com / sample dataset switch (Momo + integration)
- Evaluation tooling: metrics, blind export, combine/score; 5 formal **dev** queries labeled
- Presentation artifacts under `evaluation/results/dev/`
- Automated tests: `tests/` (17 passing at closeout)

## Not done / deferred

- Held-out **test** judgment export / scoring (10 test queries exist; rankings not exported)
- Hybrid BM25+IA or length / multi-term priors (ideas only in `evaluation/results/dev/README.md`)
- Free-text `SearchQuery.text` search
- Hierarchical / alias matching beyond Andrew’s normalizer (`chicken` ≠ `chicken breast`)
- Streamlit Cloud deploy (optional; not required for local demo)
- Merging leftover `filteringdata` branch polish (numbered steps / `.title()` names; nested `pantrysearch_code/` copy — **do not merge as-is**; Andrew’s labels already on `main`)

## Closeout verification (2026-12-08)

- Food.com smoke search: 231,635 recipes; IA ~0.2s / BM25 ~0.4s after index build
- `pytest tests/` → **17 passed**
- Dev metrics / judgments / charts / ranking examples present and unchanged
- Team branches: `frontend` and `feature/ranking` fully contained in `main`; `filteringdata` has no required merge for presentation
