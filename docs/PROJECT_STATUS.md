# Project status — PantrySearch

Last updated: 2026-12-02 (course-context review recorded)

Status reflects **actual repository contents**, not planned features.

## Summary

Foundation scaffolding is on `main`. Team roles and integration contracts are finalized in docs/code helpers. **Ranking algorithms, preprocessing, evaluation metrics, and end-to-end search are still not implemented.** A tiny synthetic sample dataset enables parallel local work.

## Team responsibilities

| Person | Ownership | Code status |
|--------|-----------|-------------|
| Ethan | BM25, ingredient-aware ranking, evaluation, `search()` dispatcher | Stubs only |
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

## What is partially implemented

- `search()` signature/docs (Ethan to implement dispatcher; still `NotImplementedError`)
- Ingredient-aware score formula (comment draft only)
- Evaluation metric function signatures (unimplemented)
- Preprocessing function signatures (unimplemented)

## What has not been started

- Food.com download / real `data/processed/recipes.jsonl`
- BM25 and ingredient-aware algorithms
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

1. Commit/push `docs/COURSE_CONTEXT.md` (+ related doc tweaks) when approved
2. Andrew: download Food.com; implement preprocessing → `data/processed/recipes.jsonl`
3. Ethan: implement `rank-bm25` baseline + ingredient-aware ranker + hand-rolled P@5/AP/MAP; wire `search()` on sample data first (see COURSE_CONTEXT)
4. Momo: Streamlit flows using sample recipes / `search()` once available
5. Everyone: draft pantry queries; collect human judgments on dev then test
6. Issy: outline slides + LaTeX report; cite Lec05 BM25 + Lec09 MAP; note A2 circular-eval caution

