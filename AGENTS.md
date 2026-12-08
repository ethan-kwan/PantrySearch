# AGENTS.md — PantrySearch

Shared working memory for humans, Cursor, and ChatGPT. Before significant work, read this file plus `docs/PROJECT_STATUS.md` and `docs/DECISIONS.md`, then inspect the actual code.

## Project objectives

INFO 376 final project: ingredient-aware recipe search over Food.com Recipes and Interactions (~231k recipes).

**Research question:** Does ingredient-aware ranking improve recipe search quality over BM25 when users query with available pantry ingredients?

**Comparison (implemented)**
- Baseline: BM25 keyword ranking (`rank-bm25` BM25Okapi, k1=1.5, b=0.75)
- Proposed: ranking that rewards ingredient coverage and penalizes missing ingredients  
  `score = coverage_weight * coverage - missing_penalty * missing_count`  
  Final weights: `coverage_weight=1.0`, `missing_penalty=0.15`

**Metrics:** Precision@5, MAP@10 (human judgments, primary); average coverage / missing count (descriptive).

**UI:** Streamlit PantryPal — ingredient pantry queries only (MVP). `SearchQuery.text` reserved/deferred.

**Evaluation status:** **Development-only** human evaluation completed for the Dec 8 presentation. Held-out test export/scoring was **not** done. Do not present or write up test-set numbers.

## Team responsibilities

| Person | Ownership |
|--------|-----------|
| Ethan | BM25, ingredient-aware ranking, evaluation metrics/experiments, unified `search()` integration, demo latency index |
| Andrew | Food.com dataset acquisition and preprocessing → `data/processed/recipes.jsonl`; normalization aliases |
| Momo | Streamlit frontend (PantryPal) |
| Issy | LaTeX report and presentation coordination |
| Everyone | Human relevance judgments and testing |

## Repository facts

- Remote: https://github.com/ethan-kwan/PantrySearch.git (renamed from `info376`; redirects still work)
- Default branch: `main`
- Preserve teammate contributions; prefer feature branches for implementation work
- Development closeout: 2026-12-08 — ranking **formulas** frozen (D32); inverted index is retrieval optimization only (D33)

## Architecture (as in repo)

```
preprocessing/   Andrew: load/clean/export Food.com → Recipe JSONL
ranking/         Ethan: BM25 + ingredient-aware + corpus_index (candidate pruning)
evaluation/      Ethan: metrics + experiments (human judgments for P@5/MAP@10)
app/             Momo: Streamlit UI (PantryPal)
common/          Shared TypedDicts, I/O helper, normalization/staples, search()
data/raw/        Local Food.com download (gitignored)
data/processed/  Local recipes.jsonl (gitignored)
data/sample/     Tiny synthetic recipes + query templates (in git)
docs/            PROJECT_STATUS.md, DECISIONS.md, COURSE_CONTEXT.md
tests/           Unit tests for pantry_fit, metrics, judgment export/scoring
```

**Data flow:** `data/raw` → preprocessing → `data/processed/recipes.jsonl` → rankers → `SearchResult` → app / evaluation.  
For local parallel work without Food.com: use `data/sample/recipes.jsonl` via `load_processed_recipes(...)`.

**Contract** (`common/interfaces.py`): `Recipe`, `SearchQuery`, `SearchResult`, `RankingMethod`, `search(...)`.  
**Shared pantry-fit:** `common/pantry_fit.py` (exact whole-ingredient match; aliases only via Andrew/`common.normalization`).  
**Live speed:** `ranking/corpus_index.py` + Streamlit `@st.cache_resource` — same scores, fewer candidates.

## Technology stack

`requirements.txt` (unpinned): pandas, numpy, rank-bm25, streamlit, matplotlib.  
Tests use pytest (install in the venv if needed: `pip install pytest`).

Run Python modules from the repo root so `import common` resolves.

## Coding conventions

- Undergraduate scope: simple modular Python; extend stubs in place
- Honor `common/interfaces.py`; both rankers must return the full `SearchResult` schema
- Use `common.normalization` for ingredient normalization and pantry staples in both rankers
- MVP queries are ingredient lists only; do not build free-text search yet (`SearchQuery.text` reserved/deferred)
- Do not overwrite teammate work; do not commit data dumps, venvs, or secrets
- Prefer feature branches; keep commits focused
- Log architectural changes in `docs/DECISIONS.md`
- **Do not change ranking score formulas** after D32 unless the team explicitly reopens evaluation

## Evaluation conventions

- Precision@5 and MAP@10 use **human relevance judgments** as primary ground truth
- Do not substitute ingredient-coverage thresholds as primary relevance labels
- Weights were finalized on **dev** only; **test** was never exported/scored — say so in the talk/report
- Average coverage / missing-ingredient count remain secondary descriptive metrics
- AP uses pooled relevant count `R` from the dual-system judgment sheet; P@k always divides by `k`
- Export judgments via `evaluation/judgment_export.py` (blind CSV); never invent final-eval labels
- Formal queries: `evaluation/queries/` (**5** dev / **10** test after D31 shrink); rubric in `evaluation/RUBRIC.md`
- Final presentation package: `evaluation/results/dev/`

## Agent workflow

- ChatGPT: project manager / advisor / second brain
- Cursor: implementation and repository management

Before significant tasks: read AGENTS + PROJECT_STATUS + DECISIONS; for ranking/eval work also read `docs/COURSE_CONTEXT.md`; verify against code.  
After significant tasks: update PROJECT_STATUS; record decisions; flag blockers/scope changes.

## Deadlines

- Presentation: December 8, 2026
- Final report: December 10, 2026
