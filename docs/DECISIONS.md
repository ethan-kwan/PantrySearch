# Decision log — PantrySearch

Newest finalized decisions first within each section.

## Accepted decisions

### D18 — Course-informed BM25 + metrics approach (2026-12-02)

**Decision:** Use the **`rank-bm25`** library for the lexical BM25 baseline; implement **Precision@k / AP / MAP** ourselves from course (Lec09) formulas; do **not** add PyTerrier/Java for the MVP. Document BM25 `k1`/`b` using Lec05 / Assignment 2 intuition. See `docs/COURSE_CONTEXT.md`.

**Rationale:** Demonstrates INFO 376 knowledge in the writeup and evaluation code while staying practical for the Dec 8 demo (no Terrier/Java teammate setup). Avoids confusing Assignment 1 raw-TF “Best Match” with BM25, and avoids Assignment 2’s circular auto-qrels.

**Status:** BM25Okapi baseline implemented in `ranking/bm25_ranker.py` (k1=1.5, b=0.75; whole-ingredient tokens). Metrics still unimplemented.

### D19 — Whole-ingredient BM25 tokens (2026-12-02)

**Decision:** Each normalized ingredient string is one BM25 term (e.g. `"green onion"`, `"chicken breast"`). Do not whitespace-split ingredients for the MVP baseline.

**Rationale:** Preserves multi-word food items as atomic units for pantry matching; aligns with shared `normalize_ingredient`.

**Consequence:** Query `"chicken"` does **not** match document token `"chicken breast"` unless preprocessing later adds aliases.

### D20 — Shared pantry-fit helper (2026-12-02)

**Decision:** Both rankers use `common.pantry_fit.pantry_fit` / `has_ingredient_overlap`.

Definitions:
- matched = recipe ingredients present in the typed pantry (exact normalized token match)
- missing = non-staple recipe ingredients absent from pantry (`PANTRY_STAPLES`)
- coverage = |recipe ingredients in pantry **or** assumed staples| / |unique recipe ingredients|

**Invariant:** if `missing` is empty and the recipe is non-empty, coverage is `1.0`.

**Rationale:** Fair method comparison and identical UI fields. Staples are assumed available for coverage so they do not silently deflate coverage while being excluded from missing.

### D21 — Ingredient-aware provisional weights (2026-12-02)

**Decision:**  
`score = coverage_weight * coverage - missing_penalty * missing_count`  
Defaults: `coverage_weight=1.0`, `missing_penalty=0.15` (configurable; **not** tuned on test).

**Rationale:** Simple interpretable starting point before human-judgment dev tuning.

### D22 — Unified `search()` dispatcher (2026-12-02)

**Decision:** `common.interfaces.search` routes to `rank_bm25` / `rank_ingredient_aware`. Optional in-memory `recipes`; otherwise loads processed JSONL.

**Rationale:** Single entry point for Streamlit and evaluation.

**Status:** Implemented.

### D23 — Temporary ranking demo UI (2026-12-02)

**Decision:** Ship interactive checks in `app/dev_ranker_demo.py` + `app/path_setup.py`, separate from Momo’s `app/streamlit_app.py`.

Display rules (demo only): Matched (count) and Missing (count) as comma-separated lists; assumed staples marked `*`; missing text in red; show Coverage `a/b = %` for both methods; show custom Score formula only for ingredient-aware.

**Rationale:** Let Ethan validate rankers without blocking or rewriting the official frontend. Streamlit puts `app/` on `sys.path`, so `path_setup.ensure_repo_root()` is required for `import common`.

### D24 — Main integration of ranking + PantryPal (2026-12-07)

**Decision:** Merge `feature/ranking` then `frontend` into `main`. Keep Momo’s PantryPal `streamlit_app.py` design; replace inline ranking/normalization with `common.interfaces.search` and shared pantry-fit. Map UI “Keyword matching” → BM25 and “Ingredient-aware ranking” → ingredient-aware. Fold frontend plural aliases into `common.normalization`.

**Rationale:** One working E2E demo on sample data for the Dec 8 presentation without overwriting UI design or forking ranking logic.

### D8 — Team responsibilities (2026-12-02)

**Decision:** Ethan — ranking, evaluation, `search()` integration. Andrew — dataset/preprocessing. Momo — Streamlit. Issy — LaTeX report/presentation. Everyone — human judgments and testing.

**Rationale:** Clear parallel ownership before Dec 8 presentation.

### D9 — Processed dataset format (2026-12-02)

**Decision:** JSONL at `data/processed/recipes.jsonl`, one `Recipe` TypedDict object per line.

**Rationale:** Simple, streaming-friendly, matches the shared schema without extra dependencies.

### D10 — Shared loader (2026-12-02)

**Decision:** `common.io.load_processed_recipes(path=...)` is the shared read helper. Default path: `data/processed/recipes.jsonl`. Sample path: `data/sample/recipes.jsonl`.

**Rationale:** Preprocessing, ranking, evaluation, and Streamlit should not invent separate loaders.

### D11 — Complete `SearchResult` for both rankers (2026-12-02)

**Decision:** BM25 and ingredient-aware methods both return full `SearchResult` fields: `matched_ingredients`, `missing_ingredients`, and `coverage`, in addition to identity + `score`.

**Rationale:** Streamlit and descriptive metrics need pantry-fit fields even when the rank score comes from BM25.

### D12 — Unified `search()` ownership (2026-12-02)

**Decision:** Ethan owns the dispatcher in `common.interfaces.search` that routes to BM25 / ingredient-aware rankers.

**Rationale:** Single integration point for app and evaluation.

### D13 — Synthetic sample dataset (2026-12-02)

**Decision:** Commit a tiny synthetic corpus under `data/sample/` for local development/testing.

**Rationale:** Ranking, evaluation, and frontend can proceed before Food.com preprocessing is ready.

### D14 — Shared normalization and pantry staples (2026-12-02)

**Decision:** Both ranking methods (and preprocessing) use `common.normalization` for ingredient normalization and pantry-staple handling.

**Rationale:** Comparable behavior across methods; avoid divergent string cleaning.

### D15 — Ingredient-only MVP queries (2026-12-02)

**Decision:** Focus on pantry ingredient lists. Defer optional free-text search (`SearchQuery.text` remains optional/unused for MVP).

**Rationale:** Matches the research question and reduces scope before Dec 8.

### D16 — Human judgments for P@5 and MAP@10 (2026-12-02)

**Decision:** Final Precision@5 and MAP@10 use human relevance judgments. Do **not** use ingredient-coverage thresholds as primary ground truth.

**Rationale:** Coverage is a system signal under test; it must not also define relevance labels.

### D17 — Dev vs held-out test queries (2026-12-02)

**Decision:** Tune ranking weights on development queries only; report final metrics on held-out test queries.

**Rationale:** Prevent overfitting weights to the evaluation set.

### D1 — Modular package layout (2026-12-02)

**Decision:** Use `preprocessing/`, `ranking/`, `evaluation/`, `app/`, `common/`, `data/`.

### D2 — Shared TypedDict + `search()` contract (2026-12-02)

**Decision:** Canonical API in `common/interfaces.py`.

### D3 — Keep large data out of git (2026-12-02)

**Decision:** Local `data/raw` and `data/processed` only; ignore large artifacts. Exception: committed `data/sample/`.

### D4 — Minimal dependency set (2026-12-02)

**Decision:** pandas, numpy, rank-bm25, streamlit, matplotlib.

### D5 — Dual-AI project memory files (2026-12-02)

**Decision:** Maintain `AGENTS.md`, `docs/PROJECT_STATUS.md`, `docs/DECISIONS.md`.

### D6 — Ingredient-aware score shape (provisional, 2026-12-02)

**Decision:**  
`score = coverage_weight * coverage - missing_penalty * missing_count`  
Defaults `1.0` / `0.15` (D21). Tune weights on **dev** only after human judgments exist.

**Status:** Implemented in `ranking/ingredient_ranker.py` (weights still provisional).

### D7 — Placeholder-first foundation (2026-12-02)

**Decision:** Ship stubs before algorithms so teammates can work in parallel.

## Session note — 2026-12-02 ranking day

Completed on `feature/ranking`: course context docs; BM25Okapi baseline; shared pantry-fit (staple-aware coverage); ingredient-aware ranker; `search()`; pantry-fit unit tests; Streamlit path fix; compact demo UI with formulas. Manual IA smoke tests recorded in `PROJECT_STATUS.md`.

Next session focus: BM25 review, method comparison discussion, start evaluation metrics (no more ranker feature work unless bugs).

### D25 — Evaluation metrics + AP pooled-R convention (2026-12-07)

**Decision:** Implement Lec09-style metrics in `evaluation/metrics.py`:

- `Precision@k` = (# relevant in top k) / **k** (denominator always `k`, even if fewer results)
- `AP@k` = `(1/R) Σ_i P(i)·rel(i)` over ranks ≤ k
- `MAP@k` = mean AP@k over queries
- Average coverage / average missing count as **descriptive** pantry-fit stats only

For human evaluation, **`R` is the pooled relevant count** for the query from the judgment sheet (unique recipes labeled relevant across the dual-system pool), not the count of relevants a single system retrieved. Passing `num_relevant=` into `average_precision` / `mean_average_precision` encodes that. Omitting it falls back to system-list `R` for unit tests only.

**Status:** Implemented + unit-tested on synthetic examples.

### D26 — Blind dual top-10 judgment export (2026-12-07)

**Decision:** Per query, retrieve top 10 from BM25 and ingredient-aware, union/dedupe by `recipe_id`, shuffle with fixed seed (`376`), export:

- Blind CSV for judges (`relevant` / `judge` / `notes` empty; no method or score columns)
- Analyst meta JSON with `retrieved_by` + per-method ranks
- Summary JSON with pool sizes

Keep **dev** and **test** query files / exports separate. Do not invent final-eval labels; do not tune weights on test. Develop and smoke-test on `data/sample/` first; point `recipes_path` at Andrew’s processed JSONL later.

**Status:** Implemented in `evaluation/judgment_export.py`; sample CLI `python -m evaluation.judgment_export`; outputs under `evaluation/output/` (gitignored).

### D27 — Merge Andrew preprocessing + expanded aliases (2026-12-07)

**Decision:** Merge `origin/filteringdata` into `main`. Preprocessing reads `data/raw/RAW_recipes.csv`, normalizes via shared `normalize_ingredients` (including salt/pepper split and Food.com aliases), writes `data/processed/recipes.jsonl`. Rankers continue to consume that JSONL unchanged.

**Status:** Merged; local run produced 231,635 recipes.

### D28 — UI corpus switch (Food.com default, sample for dev) (2026-12-07)

**Decision:** PantryPal sidebar selects **Food.com (processed)** when `data/processed/recipes.jsonl` exists, with **Sample (development)** retained. Cache recipes + BM25 index via Streamlit; pass `bm25_index` into `search()` for BM25 queries.

**Status:** Implemented in `app/streamlit_app.py` / `common.interfaces.search`.

### D29 — Judgment scorer joins labels + meta (2026-12-07)

**Decision:** `evaluation/score_judgments.py` rebuilds per-method ranked lists from meta ranks, applies filled binary labels, uses pooled R for AP/MAP, writes JSON + matplotlib P@5 / MAP@10 charts. Refuses to score unlabeled rows. Unit tests may use tiny synthetic fixtures; those fixtures are **not** final evaluation.

**Status:** Implemented + tested.

### D30 — Formal Food.com evaluation queries + multi-weight dev pool (2026-12-07)

**Decision:**
- Maintain **10 development** and **30 held-out test** pantry queries under `evaluation/queries/` (diverse sizes, cuisines, meal scenarios).
- Binary human rubric in `evaluation/RUBRIC.md` (usefulness / pantry fit / practicality; **no** fixed coverage threshold).
- For **dev** judgments only, pool top-10 from BM25 **and** IA weight candidates  
  `(coverage_weight=1.0, missing_penalty ∈ {0.05, 0.15, 0.30, 0.50})`, dedupe, shuffle, enrich CSV with scenario, minutes, tags, ingredients, instruction preview.
- Block test ranking export until weights are finalized (`allow_test_export`).
- Split blank sheets across four teammates with a shared overlap set; combine via majority vote.

**Status:** Superseded for presentation crunch by D31 (smaller pools).

### D31 — Reduced labeling load for Dec 8 (2026-12-07)

**Decision:** Cut formal eval to **5 dev** / **10 test** queries; IA candidates `missing_penalty ∈ {0.05, 0.15, 0.30}` only; keep top-10; overlap **8** rows; ~**31** judgments/teammate (~15 min). Queries chosen for scenario diversity only (not by method scores). Test rankings still blocked until weights finalized on labeled dev.

**Status:** Regenerated blind packages under `evaluation/judgments/dev/` (100 unique rows).

### D32 — Finalize mp=0.15; present development-only results (2026-12-07)

**Decision:** Keep ingredient-aware weights at `coverage_weight=1.0`, `missing_penalty=0.15`. Present **development-only** human evaluation (5 queries, 100 labels). Do **not** claim held-out test performance (test export/scoring deferred for time).

**Penalty-tie finding:** On this development pool, IA with `missing_penalty ∈ {0.05, 0.15, 0.30}` produced **identical** Precision@5 (0.080) and MAP@10 (0.021). Coverage dominates; all three retrieve near-perfect-coverage (often trivial) recipes, so the missing penalty does not change top ranks enough to move human metrics. Retaining `0.15` is the original provisional default among tied candidates.

**Dev human metrics (pooled labels):** BM25 P@5=0.640, MAP@10=0.634; IA(mp=0.15) P@5=0.080, MAP@10=0.021. Descriptive coverage favors IA (1.0 vs ~0.59) while human relevance favors BM25.

**Artifacts:** `evaluation/results/dev/` (labeled CSV, metrics JSON, presentation charts). Ranking **score formulas** frozen for presentation (no post-eval formula changes).

**Status:** Documented for Dec 8 presentation / report handoff.

### D33 — Inverted corpus index for live search latency (2026-12-08)

**Decision:** Add `ranking/corpus_index.py` (ingredient → recipe postings) and pass it through `search()` / Streamlit `@st.cache_resource`. Rankers still use the same scoring formulas; they only skip zero-overlap recipes and defer `SearchResult` construction to top‑k (IA uses a light score pass + heap). BM25 scores candidates via `get_batch_scores` when postings exist. PantryPal also fragment-scopes ranking toggles and caches search results so UI clicks do not re-rank.

**Rationale:** Full scans of ~231k recipes made “Find my recipes” feel multi-second in the demo. Candidate pruning preserves ranking among overlapping recipes while cutting query time to ~0.1–0.3s after the one-time index build.

**Status:** Implemented for presentation demo UX; eval metrics already frozen under D32 (no formula change).

### D34 — Development closeout; GitHub rename to PantrySearch (2026-12-08)

**Decision:** Close active feature development for the Dec 8 presentation. Document accomplishments, limitations, and future work in `AGENTS.md` / `PROJECT_STATUS.md`. Point `origin` at https://github.com/ethan-kwan/PantrySearch.git (GitHub rename from `info376`; redirects remain). Do **not** merge leftover `origin/filteringdata` polish into `main` for closeout: Andrew’s judgment labels are already on `main`; the branch also contains a nested `pantrysearch_code/` copy and a preprocessing formatting change (numbered steps / title-case names) that would regenerate the corpus after eval freeze.

**Status:** Closeout complete; presentation uses development-only metrics only.

## Unresolved questions

- Whether a BM25+IA hybrid (or min-length / multi-term overlap prior) would fix IA’s trivial high-coverage hits — ideas only; not implemented
- Held-out test labeling/scoring after the presentation if time remains
- Whether BM25 should index only ingredients (current) vs name+ingredients later?
- Further ingredient alias / hierarchy work (`chicken` vs `chicken breast`)?
- Optional Streamlit Cloud hosting for a public demo link

## Rejected / deferred

- Free-text search in MVP — deferred (D15)
- Coverage-threshold pseudo-labels as primary IR ground truth — rejected (D16)
- PyTerrier/Terrier as PantrySearch runtime — deferred/rejected for MVP (D18); keep as course background only
- Assignment 1 raw-TF “Best Match” as the project BM25 baseline — rejected (wrong method)
- PageRank / MovieLens CF–MF in the Dec 8 MVP — deferred / out of scope
- Extra frameworks / major restructuring — deferred
- Pinning dependency versions — deferred until nearer submission if needed
- Merging `filteringdata` nested `pantrysearch_code/` tree — rejected (duplicate / accidental)
