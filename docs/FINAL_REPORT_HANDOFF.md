# PantrySearch — Final Research Report Handoff

**Course:** INFO 376 (Autumn 2026)  
**Repository:** https://github.com/ethan-kwan/PantrySearch  
**Prepared:** 2026-12-09 (post-presentation; report due 2026-12-10)  
**Audience:** Issy / team writing the LaTeX final report  

This document is a **fact-checked** technical handoff grounded in the repository as of closeout commit on `main`. It does **not** introduce new experiments, change algorithms, or invent results.

### Critical evaluation disclaimer (use in abstract / methods / results)

> **All reported human IR metrics are development-only.** We completed labeling and scoring on **5 development queries** (100 pooled judgments). A held-out **test** query file exists (`evaluation/queries/test_queries.json`, 10 queries), but **test rankings were never exported and no held-out test evaluation was performed.** Do not claim independent test-set performance.

Distinguish throughout:

| Implemented (shipped) | Proposed only (not implemented) |
|-----------------------|----------------------------------|
| BM25 + ingredient-aware ranking | BM25+IA hybrid / α-blend |
| Exact whole-ingredient match + aliases in normalizer | Hierarchical match (`chicken` → `chicken breast`) |
| Inverted index for candidate pruning (same scores) | Free-text `SearchQuery.text` search |
| Dev human eval + charts | Held-out test labeling/scoring |
| PantryPal Streamlit UI | Streamlit Cloud deploy |

---

## 1. Research question and motivation

**Research question** (from `README.md`, `AGENTS.md`):

> Does ingredient-aware ranking improve recipe search quality over BM25 when users query with available pantry ingredients?

**Motivation.** Home cooks often search from what is already in the pantry rather than from a dish name. Classic keyword ranking (BM25) treats pantry ingredients as query terms over recipe ingredient bags, but does not explicitly optimize for “how much of this recipe can I make?” vs “how many shopping-list items remain?” PantrySearch compares:

1. **Baseline:** BM25 over normalized ingredient tokens.
2. **Proposed:** a custom score that rewards pantry **coverage** and penalizes **missing** (non-staple) ingredients.

**Primary evaluation claim type:** human usefulness of top results (binary relevance), **not** coverage as ground truth (`docs/DECISIONS.md` D16; `evaluation/RUBRIC.md`).

**Key references:** `README.md`, `AGENTS.md`, `docs/COURSE_CONTEXT.md` (course BM25 / P@k / AP / MAP framing).

---

## 2. Dataset source, statistics, schema, and preprocessing

### Source

- **Dataset:** [Food.com Recipes and Interactions](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions) (Kaggle: `shuyangli94/food-com-recipes-and-user-interactions`).
- **Raw input used:** `data/raw/RAW_recipes.csv` (gitignored; download instructions in `README.md`).
- Interactions CSV is optional for ranking (not required by the MVP pipeline).

### Statistics (processed corpus)

| Quantity | Value | Evidence |
|----------|------:|----------|
| Processed recipes | **231,635** | `docs/PROJECT_STATUS.md`; local `data/processed/recipes.jsonl` line count at closeout |
| Sample corpus (committed) | 8 recipes | `data/sample/recipes.jsonl` |

Raw Food.com is often cited as ~231k recipes; our export after cleaning matches **231,635** lines in `recipes.jsonl`.

### Schema (`Recipe`)

Defined in `common/interfaces.py` (`Recipe` TypedDict):

| Field | Type | Role |
|-------|------|------|
| `recipe_id` | `str` | Stable ID from Food.com `id` |
| `name` | `str` | Recipe title |
| `ingredients` | `list[str]` | **Normalized** unique ingredient tokens |
| `instructions` | `str` | Steps joined with newlines |
| `minutes` | `Optional[int]` | Cook/prep minutes (invalid/negative → `None`) |
| `tags` | `list[str]` | Food.com tags |

Loader: `common.io.load_processed_recipes` (default path `data/processed/recipes.jsonl`; sample via `SAMPLE_RECIPES_PATH`).

### Preprocessing (Andrew)

**Module:** `preprocessing/prepare_recipes.py`

Pipeline (`load_raw_recipes` → `prepare_recipes`):

1. Read `RAW_recipes.csv` with required columns: `id`, `name`, `ingredients`, `steps`, `minutes`, `tags`.
2. Parse list-like fields with `ast.literal_eval` (`ingredients`, `steps`, `tags`).
3. Normalize ingredients via `common.normalization.normalize_ingredients`; dedupe with `dict.fromkeys`.
4. Join steps into `instructions`; collapse whitespace in `name`.
5. Skip rows missing id/name/ingredients/instructions or duplicate `recipe_id`.
6. Write one JSON object per line to `data/processed/recipes.jsonl`.

**CLI (from repo root):**

```bash
source .venv/bin/activate
PYTHONPATH=. python -m preprocessing.prepare_recipes
```

**Decision:** D27 (merge Andrew preprocessing + expanded aliases).

---

## 3. Ingredient normalization, aliases, and pantry staple assumptions

**Module:** `common/normalization.py`  
**Shared use:** preprocessing, both rankers, UI pantry adds, `common.pantry_fit` (D14).

### Normalization (`normalize_ingredient` / `normalize_ingredients`)

1. Strip, lowercase.
2. Replace non-alphanumeric characters with spaces; collapse whitespace.
3. Map through `INGREDIENT_ALIASES` when present (plurals, garlic cloves → garlic, green onion variants, cheese shorthand, mince → ground *, etc.).
4. Special case: split combined “salt and pepper”-style tokens into two ingredients via regex.

**Matching rule (MVP):** after normalization, comparison is **exact whole-token equality**. Multi-word tokens stay atomic (e.g. `"chicken breast"`). Query `"chicken"` does **not** match `"chicken breast"` (`common/pantry_fit.py` docstring; D19).

### Pantry staples (`PANTRY_STAPLES`)

Assumed available for **coverage** and excluded from **missing**:

```text
salt, pepper, black pepper, water, oil, olive oil, vegetable oil,
sugar, butter, flour, garlic powder, onion powder
```

Helpers: `is_pantry_staple`, `non_staple_ingredients`.

### Pantry-fit definitions (`common.pantry_fit.pantry_fit`)

For pantry query ingredients \(P\) and recipe ingredients \(R\) (both normalized, unique):

- **matched** = recipe terms present in the typed pantry  
- **missing** = non-staple recipe terms absent from the pantry  
- **coverage** = \(|\{r \in R : r \in P \lor r \in \mathrm{STAPLES}\}| \,/\, |R|\)  
- **Invariant:** if `missing` is empty and \(R\) nonempty → coverage \(= 1.0\)

Both BM25 and ingredient-aware **display** the same pantry-fit fields on every `SearchResult` (D20).

---

## 4. System architecture and retrieval pipeline

### Package layout

```text
preprocessing/   → Food.com → recipes.jsonl
common/          → interfaces, io, normalization, pantry_fit, search()
ranking/         → bm25_ranker, ingredient_ranker, corpus_index
evaluation/      → metrics, judgment export/combine/score, queries, results/dev
app/             → streamlit_app.py (PantryPal)
tests/           → unit tests
docs/            → PROJECT_STATUS, DECISIONS, COURSE_CONTEXT, this handoff
```

### Data flow

```text
data/raw/RAW_recipes.csv
    → preprocessing.prepare_recipes
    → data/processed/recipes.jsonl
    → load_processed_recipes / Streamlit cache
    → (optional) build_corpus_index / build_bm25_index
    → common.interfaces.search(method=…)
    → list[SearchResult]
    → PantryPal UI  |  evaluation judgment export / scoring
```

### Unified entry point

`common.interfaces.search(query, method, top_k, recipes=None, bm25_index=None, corpus_index=None)`

- `method="bm25"` → `ranking.bm25_ranker.rank_bm25`
- `method="ingredient_aware"` → `ranking.ingredient_ranker.rank_ingredient_aware`
- MVP queries use `SearchQuery.ingredients` only; `text` is reserved/unused (D15)

### UI

`app/streamlit_app.py` (PantryPal; Momo design + backend wiring). Sidebar dataset toggle: Food.com processed vs sample (D28). Calls `search()` with cached indexes.

**Decisions:** D1–D2, D22, D24, D28.

---

## 5. BM25 implementation and parameters

**Module:** `ranking/bm25_ranker.py`  
**Library:** `rank_bm25.BM25Okapi`  
**Course alignment:** `docs/COURSE_CONTEXT.md`, D18 / D19

### Representation

- **Document:** unique normalized ingredient strings for one recipe (`recipe_document_tokens`) — whole ingredients as tokens (not whitespace-split).
- **Query:** unique normalized pantry ingredients (`query_tokens`).

### Parameters

| Parameter | Value | Location |
|-----------|------:|----------|
| \(k_1\) | **1.5** | `DEFAULT_K1` |
| \(b\) | **0.75** | `DEFAULT_B` |

### Ranking behavior (`rank_bm25`)

1. Build or reuse `BM25RecipeIndex` (`build_bm25_index`).
2. Restrict to recipes with ≥1 pantry overlap (postings on the BM25 index when available; else scan).
3. Score candidates (`get_batch_scores` when available, else full `get_scores`).
4. Sort by descending score, tie-break ascending `recipe_id`.
5. Attach pantry-fit via `pantry_fit` / `pantry_fit_normalized`.

**Not used as baseline:** Assignment 1 raw-TF “Best Match” (explicitly rejected in `COURSE_CONTEXT.md` / deferred list).

---

## 6. Ingredient-aware ranking formula and parameters

**Module:** `ranking/ingredient_ranker.py`  
**Decisions:** D6 / D21 / D32

### Formula

\[
\mathrm{score} = w_c \cdot \mathrm{coverage} - w_m \cdot |\mathrm{missing}|
\]

Implemented as `ingredient_aware_score(coverage, missing_count, coverage_weight, missing_penalty)`.

### Final parameters (development finalize)

| Parameter | Final value | Notes |
|-----------|------------:|-------|
| `coverage_weight` (\(w_c\)) | **1.0** | Fixed across IA candidates |
| `missing_penalty` (\(w_m\)) | **0.15** | Retained among tied candidates (D32) |

### Dev weight candidates compared (not test)

In judgment pooling (`evaluation/judgment_export.py` `DEFAULT_IA_WEIGHT_CANDIDATES`):

- \((w_c, w_m) \in \{(1.0, 0.05), (1.0, 0.15), (1.0, 0.30)\}\)

### Ranking behavior (`rank_ingredient_aware`)

1. Normalize pantry; exclude zero-overlap recipes.
2. Compute coverage / missing via shared pantry-fit; apply score formula.
3. Sort by descending score, tie-break `recipe_id`; return top‑k full `SearchResult`s.

With `corpus_index`, scoring uses a light pass + heap for top‑k, then fills matched/missing lists — **same formula** (D33).

---

## 7. Inverted indexing, caching, and performance improvements

**Implemented for demo latency; does not change ranking formulas** (D33).

### Corpus inverted index

**Module:** `ranking/corpus_index.py`

- `build_corpus_index(recipes)` → `RecipeCorpusIndex` with per-recipe normalized ingredient lists/sets and `postings: term → [recipe indexes]`.
- `candidate_indices(corpus, pantry_terms)` → union of postings for pantry terms (recipes with ≥1 overlap).

Wired through `search(..., corpus_index=...)` and Streamlit `@st.cache_resource` (`_cached_corpus_index` in `app/streamlit_app.py`).

### BM25-side postings

`build_bm25_index` also builds term postings aligned to the BM25 document list; `rank_bm25` scores only overlapping candidates via `get_batch_scores` when possible.

### Streamlit caching / UX

- `@st.cache_data` / `@st.cache_resource` for recipes, corpus index, BM25 index, `recipes_by_id`.
- Ranking-method toggle + Find button in `@st.fragment` so priority clicks do not full-rerun search.
- Search results stored in `st.session_state` and recomputed only when Find is clicked / cache key changes.

### Observed smoke timings (closeout, not a formal benchmark)

From `docs/PROJECT_STATUS.md` (2026-12-08): after index build, example pantry search ≈ **0.2s IA** / **≈0.4s BM25** on the full Food.com corpus. First load still pays one-time index construction.

---

## 8. Evaluation methodology, query selection, pooling, judgments, and voting

**Primary ground truth:** human binary relevance (D16). Coverage is **not** allowed as a hard labeling rule (`evaluation/RUBRIC.md`).

### Query selection

| Split | File | Count | Role |
|-------|------|------:|------|
| **dev** | `evaluation/queries/dev_queries.json` | **5** | Weight comparison + reported metrics |
| **test** | `evaluation/queries/test_queries.json` | **10** | Held out; **not exported / not scored** |

Reduced from an earlier 10/30 plan for labeling time (D31). Queries chosen for **scenario diversity** (breakfast, pasta, chicken/rice, Tex-Mex, stir-fry), not by peeking at method scores.

**Dev pantry scenarios (for report tables):**

| ID | Scenario | Ingredients |
|----|----------|-------------|
| `dev_01` | Quick breakfast omelette / scramble | egg, spinach, cheese |
| `dev_02` | Weeknight vegetarian pasta | pasta, tomato, garlic, olive oil |
| `dev_03` | Chicken and rice dinner | chicken breast, rice, garlic, onion, soy sauce |
| `dev_04` | Taco / Tex-Mex night | ground beef, onion, garlic, tomato, tortilla, cheddar cheese |
| `dev_05` | Vegetarian Asian stir-fry | tofu, soy sauce, ginger, garlic, broccoli, sesame oil, rice |

### Pooling (blind dual/multi-system export)

**Module:** `evaluation/judgment_export.py` (D26, D30)

Per dev query:

1. Retrieve **top 10** from BM25.
2. Retrieve **top 10** from each IA weight candidate \((1.0, 0.05)\), \((1.0, 0.15)\), \((1.0, 0.30)\).
3. **Union / dedupe** by `recipe_id`.
4. **Shuffle** with fixed seed **376** (blind to method/weights).
5. Export blind CSV (no method/score columns) + analyst-only meta JSON.

Final labeled pool size: **100** unique judgment rows (`evaluation/results/dev/`).

### Assignment / labeling workflow

- Rubric: `evaluation/RUBRIC.md`  
- Quick guide: `evaluation/JUDGING_GUIDE.md`  
- Splitter: `evaluation/assign_judgments.py` — 4 judges, **8 overlap** rows + exclusive shares (~31 rows/person).  
- Assignments: `evaluation/judgments/dev/assignments/judgments_dev_{andrew,ethan,issy,momo}.csv`

Judges mark `relevant` ∈ {0,1}, `judge`, optional `notes`. Sheets are blinded; meta must not be opened while labeling.

### Combining labels / majority voting

**Module:** `evaluation/combine_judgments.py`

- Single-annotator rows: that label stands (`agreement.single`).
- Overlap rows: **majority vote**; ties left blank for adjudication (or `--prefer`).
- Final package agreement summary (`evaluation/results/dev/final_dev_metrics.json`):

| Category | Count |
|----------|------:|
| agreed (overlap) | 4 |
| disagreed (overlap; majority applied) | 4 |
| single annotator | 92 |
| unlabeled | 0 |
| ties | 0 |

**Label totals:** 31 relevant / 69 irrelevant.

**Process note (transparency):** Issy’s exclusive rows were labeled by Ethan to complete the pool after Momo/Andrew/Ethan submissions (`evaluation/results/dev/README.md` limitations). Report this as a limitation on annotator independence for those rows.

### Scoring

**Module:** `evaluation/score_judgments.py` — joins labeled CSV + meta ranks; computes P@5 / MAP@10 with **pooled \(R\)** per query; writes charts.

Pooled relevant counts \(R\) used for AP:

| Query | Pooled \(R\) |
|-------|-------------:|
| dev_01 | 7 |
| dev_02 | 7 |
| dev_03 | 6 |
| dev_04 | 5 |
| dev_05 | 6 |

---

## 9. Evaluation metric definitions and formulas

**Module:** `evaluation/metrics.py` (D25; Lec09-style)

### Precision@k

\[
P@k = \frac{\#\{\text{relevant in top }k\}}{k}
\]

Denominator is **always** \(k\), even if fewer than \(k\) results exist (`precision_at_k`). Report uses **\(k=5\)**.

### Average Precision@k (AP@k)

\[
\mathrm{AP@k} = \frac{1}{R} \sum_{i=1}^{\min(n,k)} P(i)\cdot \mathrm{rel}(i)
\]

where \(P(i)\) is precision at rank \(i\) when rank \(i\) is relevant, and **\(R\)** is the **pooled** number of unique recipes labeled relevant for that query on the judgment sheet (not system-only hits). Prefer passing `num_relevant=` into `average_precision`. Report uses **\(k=10\)**.

### MAP@k

\[
\mathrm{MAP@k} = \frac{1}{|Q|} \sum_{q \in Q} \mathrm{AP@k}(q)
\]

(`mean_average_precision`).

### Descriptive pantry-fit (secondary; not relevance)

- `average_coverage(results)` — mean `SearchResult.coverage`
- `average_missing_ingredients(results)` — mean `|missing_ingredients|`

These describe retrieved lists; they must **not** be presented as the primary answer to the research question.

---

## 10. Final development results, penalty comparison, and ranking examples

**Source of truth:** `evaluation/results/dev/README.md`, `evaluation/results/dev/final_dev_metrics.json`  
**Scope:** **development-only** (D32). **No held-out test results exist.**

### Primary human metrics

| Method | Precision@5 | MAP@10 |
|--------|------------:|-------:|
| BM25 | **0.640** | **0.634** |
| Ingredient-aware (`mp=0.15`) | 0.080 | 0.021 |

### Descriptive pantry-fit (secondary)

| Method | Avg coverage | Avg missing |
|--------|-------------:|------------:|
| BM25 | 0.585 | 3.24 |
| Ingredient-aware (`mp=0.15`) | 1.000 | 0.00 |

**Interpretation for the report:** On this development pool, **human relevance favors BM25**, while **descriptive coverage favors ingredient-aware**. That tension is central: IA optimizes pantry coverage and can surface trivial high-coverage items that judges mark irrelevant under the usefulness rubric.

### Penalty weight comparison (dev only)

All three IA settings produced **identical** human P@5 (0.080) and MAP@10 (0.021):

| System key | P@5 | MAP@10 |
|------------|----:|-------:|
| `ia_cw1_mp0.05` | 0.080 | 0.021 |
| `ia_cw1_mp0.15` | 0.080 | 0.021 |
| `ia_cw1_mp0.3` | 0.080 | 0.021 |

**Why they tied:** coverage dominates; candidates retrieve near-perfect-coverage (often trivial) recipes, so changing \(w_m\) does not reorder tops enough to change labels/metrics. Team retained **`mp=0.15`** as the original provisional default among ties (D32).

### Ranking examples (top-1; illustrative)

From `evaluation/results/dev/README.md` / `final_dev_metrics.json` (`ranking_examples_top1`):

| Query | BM25 top-1 | IA (`mp=0.15`) top-1 |
|-------|------------|----------------------|
| dev_01 | passover cheese puff (cov≈0.5, miss=3) | galuska for stew dumplings (cov=1.0, miss=0) |
| dev_02 | pasta wtih no cook tomato mozzarella sauce | **tomato paste** |
| dev_03 | chicken fried rice | **julia child method of preparing garlic** |
| dev_04 | tortilla casserole oamc | **tomato paste** |
| dev_05 | ginger noodles with tofu | crystallized ginger ginger syrup ginger sugar |

These examples support the narrative that IA can prefer prep/trivial high-coverage hits over meal-like BM25 results.

### Figures to include in the LaTeX report

All under `evaluation/results/dev/charts/`:

| File | Suggested figure use |
|------|----------------------|
| `presentation_precision_at_5.png` | Primary IR comparison (P@5) |
| `presentation_map_at_10.png` | Primary IR comparison (MAP@10) |
| `presentation_avg_coverage.png` | Secondary descriptive metric |
| `presentation_avg_missing.png` | Secondary descriptive metric |
| `presentation_penalty_tie.png` | IA weight sensitivity / tie explanation |

Also cite: `evaluation/results/dev/README.md` for captions/limitations text; `final_dev_metrics.json` for exact numeric values.

---

## 11. Limitations and proposed future work

### Limitations (implemented system + completed eval)

1. **Development-only evaluation** — 5 queries, 100 labels; **no held-out test** export/scoring (time).
2. **Exact whole-ingredient matching** — `chicken` ≠ `chicken breast` limits recall/pantry fit.
3. **IA objective ≠ human usefulness** — coverage-driven scores elevate trivial/prep recipes.
4. **Small / uneven annotation** — mostly single-annotator labels; 8 overlap rows only; Issy exclusives completed by Ethan.
5. **Food.com noise** — titles/steps quality varies; preprocessing skips bad rows but does not judge “is this a meal?”
6. **MVP scope** — ingredient queries only; no free-text title/instruction search.

### Proposed future work (**not implemented**)

From `evaluation/results/dev/README.md` / `final_dev_metrics.json` `hybrid_improvement_ideas` and `docs/DECISIONS.md` unresolved list:

- Hybrid: \(\mathrm{final} = \alpha\cdot\mathrm{normalize}(\mathrm{BM25}) + (1-\alpha)\cdot\mathrm{IA}\) (tune \(\alpha\) on **dev** only if revisiting).
- Minimum non-staple ingredient count / length prior against single-ingredient pages.
- Require overlap with ≥\(k\) distinct pantry terms before IA ranking.
- Down-weight matches that are only staples or a single aromatic (e.g. garlic).
- Post-filter: high coverage but non-meal tags / very short ingredient lists.
- Richer alias / hierarchy matching; optional free-text channel.
- Complete **held-out test** judgment export and scoring if time remains after the report.
- Optional public Streamlit Cloud hosting.

Do **not** describe these as features of the submitted system.

---

## 12. Team contributions and reproducibility instructions

### Team contributions

| Person | Implemented contributions |
|--------|---------------------------|
| **Andrew** | Food.com acquisition/preprocessing (`preprocessing/prepare_recipes.py`); expanded `INGREDIENT_ALIASES` / normalization; development judgment labels |
| **Ethan** | BM25 + ingredient-aware rankers; `pantry_fit`; unified `search()`; evaluation metrics/export/combine/score; inverted index + UI caching; formal queries; finalize metrics/charts; report handoff docs |
| **Momo** | PantryPal Streamlit UI (`app/streamlit_app.py`); UI feedback polish; development judgment labels |
| **Issy** | LaTeX report and presentation coordination |
| **Everyone** | Human relevance judgments / testing |

Repository memory: `AGENTS.md`, `docs/PROJECT_STATUS.md`, `docs/DECISIONS.md`.

### Reproducibility

**Environment**

```bash
git clone https://github.com/ethan-kwan/PantrySearch.git
cd PantrySearch
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install pytest   # for tests
```

**Data**

1. Download Food.com from Kaggle into `data/raw/` (`RAW_recipes.csv`).
2. Build processed JSONL:

```bash
PYTHONPATH=. python -m preprocessing.prepare_recipes
```

**Website (PantryPal)**

```bash
streamlit run app/streamlit_app.py
```

Select Food.com when `data/processed/recipes.jsonl` exists (sidebar). First load builds cached indexes.

**Unit tests**

```bash
PYTHONPATH=. python -m pytest tests/ -v
```

Closeout status: **17 passed** (`docs/PROJECT_STATUS.md`).

**Reproduce development metric package (labels already exist — does not invent labels)**

Artifacts to cite as-is: `evaluation/results/dev/`.

Optional re-score (if tooling paths match local checkout):

```bash
PYTHONPATH=. python -m evaluation.score_judgments \
  --labeled evaluation/results/dev/judgments_dev_labeled.csv \
  --out-dir evaluation/results/dev
```

Blind export for **test** must remain blocked until/unless the team explicitly unlocks it; weights were finalized on **dev** only, and test was never run.

**Dependencies** (`requirements.txt`, unpinned): pandas, numpy, rank-bm25, streamlit, matplotlib.

---

## Suggested report outline mapping

| Report section | Use this handoff § | Key repo paths |
|----------------|--------------------|----------------|
| Introduction / RQ | §1 | `README.md`, `AGENTS.md` |
| Dataset | §2 | `preprocessing/prepare_recipes.py`, `common/interfaces.py` |
| Methods — matching | §3 | `common/normalization.py`, `common/pantry_fit.py` |
| Methods — system | §4 | `common/interfaces.py`, `app/streamlit_app.py` |
| Methods — BM25 | §5 | `ranking/bm25_ranker.py`, `docs/COURSE_CONTEXT.md` |
| Methods — IA | §6 | `ranking/ingredient_ranker.py` |
| Implementation notes | §7 | `ranking/corpus_index.py`, D33 |
| Evaluation design | §8–§9 | `evaluation/*`, `RUBRIC.md` |
| Results | §10 | `evaluation/results/dev/` + charts |
| Discussion / future | §11 | limitations + **proposed only** hybrids |
| Appendix / repro | §12 | `README.md` |

---

## Checklist for report authors

- [ ] State **development-only** evaluation in abstract, methods, and results.
- [ ] Do **not** invent or imply held-out test numbers.
- [ ] Report BM25 vs IA on **human** P@5 / MAP@10 as primary.
- [ ] Report coverage/missing as **secondary / descriptive**.
- [ ] Explain IA penalty **tie** and why `mp=0.15` was retained.
- [ ] Include at least P@5 and MAP@10 figures; optionally coverage, missing, penalty-tie.
- [ ] Include 1–2 ranking examples showing IA trivial hits vs BM25 meal-like hits.
- [ ] Separate **implemented** system from **future** hybrids.
- [ ] Cite team roles and reproducibility steps.
- [ ] Prefer numeric values from `final_dev_metrics.json` over rounded memory.
