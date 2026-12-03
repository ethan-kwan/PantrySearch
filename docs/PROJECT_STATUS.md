# Project status — PantrySearch

Last updated: 2026-12-02 (BM25 baseline implemented locally on `feature/ranking`)

Status reflects **actual repository contents**, not planned features.

## Summary

Shared foundation is on `main`. Course context docs are on `feature/ranking`. **BM25 baseline is implemented locally** in `ranking/bm25_ranker.py` (tested on `data/sample/recipes.jsonl`) but **not committed yet** pending approval. Ingredient-aware ranking, `search()` wiring, evaluation metrics, and Food.com preprocessing remain unfinished.

## Team responsibilities

| Person | Ownership | Code status |
|--------|-----------|-------------|
| Ethan | BM25, ingredient-aware ranking, evaluation, `search()` dispatcher | BM25 done locally; others stubbed |
| Andrew | Food.com dataset + preprocessing → `recipes.jsonl` | Stub only |
| Momo | Streamlit frontend | UI shell only |
| Issy | LaTeX report + presentation coordination | Not in repo yet |
| Everyone | Human relevance judgments + testing | Query templates in `data/sample/` |

## What is implemented and working

- README / folder layout / `.gitignore` / `requirements.txt`
- Shared types in `common/interfaces.py`
- Streamlit UI shell (ingredient input → calls stub `search()`)
- Shared `load_processed_recipes()` helper
- Shared ingredient normalization + pantry staple helpers
- Synthetic `data/sample/recipes.jsonl` plus dev/test query templates
- Project memory docs (`AGENTS.md`, `docs/*`) including `docs/COURSE_CONTEXT.md`
- **BM25 baseline** (`rank_bm25.BM25Okapi`, k1=1.5, b=0.75): reusable index, full `SearchResult`, overlap filter, edge-case handling — local on `feature/ranking`, awaiting commit approval

## What is partially implemented

- `search()` signature/docs (still `NotImplementedError`; not yet dispatching to BM25)
- Ingredient-aware score formula (comment draft only)
- Evaluation metric function signatures (unimplemented)
- Preprocessing function signatures (unimplemented)

## What has not been started

- Food.com download / real `data/processed/recipes.jsonl`
- Ingredient-aware ranking algorithm
- Human judgment collection
- Metric implementations and experiment runs
- Report/presentation materials
- Wiring live search in Streamlit beyond the stub warning

## Blockers / risks

- Real dataset still needed for final experiments (Andrew)
- Human judgments needed before final P@5 / MAP@10 (everyone)
- Tight deadlines: presentation Dec 8, report Dec 10, 2026
- Weight tuning must stay on dev queries only (do not fit on test)

## Next steps

1. Approve/commit/push BM25 implementation on `feature/ranking`
2. Ethan: ingredient-aware ranker; wire `search()`; implement P@5/AP/MAP
3. Andrew: download Food.com; implement preprocessing → `data/processed/recipes.jsonl`
4. Momo: Streamlit flows using sample recipes / `search()` once available
5. Everyone: draft pantry queries; collect human judgments on dev then test
6. Issy: outline slides + LaTeX report; cite Lec05 BM25 + Lec09 MAP; note A2 circular-eval caution
7. Watch BM25 scaling / exact ingredient-token matching limits on full Food.com corpus

