# AGENTS.md — PantrySearch

Shared working memory for humans, Cursor, and ChatGPT. Before significant work, read this file plus `docs/PROJECT_STATUS.md` and `docs/DECISIONS.md`, then inspect the actual code.

## Project objectives

INFO 376 final project: ingredient-aware recipe search over Food.com Recipes and Interactions (~231k recipes).

**Research question:** Does ingredient-aware ranking improve recipe search quality over BM25 when users query with available pantry ingredients?

**Planned comparison**
- Baseline: BM25 keyword ranking
- Proposed: ranking that rewards ingredient coverage and penalizes missing ingredients

**Planned metrics:** Precision@5, MAP@10, average ingredient coverage, average missing ingredient count.

**Planned UI:** Streamlit search by available ingredients (ingredient queries only for MVP).

## Team responsibilities

| Person | Ownership |
|--------|-----------|
| Ethan | BM25, ingredient-aware ranking, evaluation metrics/experiments, unified `search()` integration |
| Andrew | Food.com dataset acquisition and preprocessing → `data/processed/recipes.jsonl` |
| Momo | Streamlit frontend |
| Issy | LaTeX report and presentation coordination |
| Everyone | Human relevance judgments and testing |

## Repository facts

- Remote: https://github.com/ethan-kwan/info376.git
- Default branch: `main`
- Preserve teammate contributions; prefer feature branches for implementation work

## Architecture (as in repo)

```
preprocessing/   Andrew: load/clean/export Food.com → Recipe JSONL
ranking/         Ethan: BM25 + ingredient-aware rankers
evaluation/      Ethan: metrics + experiments (human judgments for P@5/MAP@10)
app/             Momo: Streamlit UI
common/          Shared TypedDicts, I/O helper, normalization/staples, search()
data/raw/        Local Food.com download (gitignored)
data/processed/  Local recipes.jsonl (gitignored)
data/sample/     Tiny synthetic recipes + dev/test query templates (in git)
docs/            PROJECT_STATUS.md, DECISIONS.md, COURSE_CONTEXT.md
```

**Data flow:** `data/raw` → preprocessing → `data/processed/recipes.jsonl` → rankers → `SearchResult` → app / evaluation.  
For local parallel work without Food.com: use `data/sample/recipes.jsonl` via `load_processed_recipes(...)`.

**Contract** (`common/interfaces.py`): `Recipe`, `SearchQuery`, `SearchResult`, `RankingMethod`, `search(...)`.  
**Shared pantry-fit:** `common/pantry_fit.py` (exact whole-ingredient match; aliases only via Andrew/`common.normalization`).

## Technology stack

`requirements.txt` (unpinned): pandas, numpy, rank-bm25, streamlit, matplotlib.

Run Python modules from the repo root so `import common` resolves.

## Coding conventions

- Undergraduate scope: simple modular Python; extend stubs in place
- Honor `common/interfaces.py`; both rankers must return the full `SearchResult` schema
- Use `common.normalization` for ingredient normalization and pantry staples in both rankers
- MVP queries are ingredient lists only; do not build free-text search yet (`SearchQuery.text` reserved/deferred)
- Do not overwrite teammate work; do not commit data dumps, venvs, or secrets
- Prefer feature branches; keep commits focused
- Log architectural changes in `docs/DECISIONS.md`

## Evaluation conventions

- Precision@5 and MAP@10 use **human relevance judgments** as primary ground truth
- Do not substitute ingredient-coverage thresholds as primary relevance labels
- Tune weights on **dev** queries; report final numbers on held-out **test** queries
- Average coverage / missing-ingredient count remain secondary descriptive metrics
- AP uses pooled relevant count `R` from the dual-system judgment sheet; P@k always divides by `k`
- Export judgments via `evaluation/judgment_export.py` (blind CSV); never invent final-eval labels
- Formal queries live in `evaluation/queries/` (10 dev / 30 test); rubric in `evaluation/RUBRIC.md`
- Do not export held-out test rankings until IA weights are finalized on labeled **dev** data

## Agent workflow

- ChatGPT: project manager / advisor / second brain
- Cursor: implementation and repository management

Before significant tasks: read AGENTS + PROJECT_STATUS + DECISIONS; for ranking/eval work also read `docs/COURSE_CONTEXT.md`; verify against code.  
After significant tasks: update PROJECT_STATUS; record decisions; flag blockers/scope changes.

## Deadlines

- Presentation: December 8, 2026
- Final report: December 10, 2026
