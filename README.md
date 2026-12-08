# PantrySearch

Ingredient-aware recipe search engine for INFO 376 (Autumn 2026).

## Project Overview

PantrySearch helps users find recipes based on the ingredients they already have. We compare a traditional **BM25** keyword ranking baseline against a **custom ingredient-aware ranking** method that rewards ingredient coverage and penalizes missing ingredients.

**Research question:** Does ingredient-aware ranking improve recipe search quality over BM25 when users query with available pantry ingredients?

**Dataset:** [Food.com Recipes and Interactions](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions) (231,637 recipes).

**Evaluation metrics:**
- Precision@5 and MAP@10 (human relevance judgments; primary)
- Average ingredient coverage and average missing ingredient count (descriptive)
- **Presentation status:** development-only human evaluation completed; held-out test deferred for time

**Development results (5 queries / 100 labels; NOT test):** BM25 P@5=0.640, MAP@10=0.634; ingredient-aware (`missing_penalty=0.15`) P@5=0.080, MAP@10=0.021. Details and charts: `evaluation/results/dev/`.

## Dataset Setup

1. Create a free [Kaggle](https://www.kaggle.com/) account if needed.
2. Download the Food.com Recipes and Interactions dataset:
   - Dataset page: https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions
   - Or via Kaggle CLI: `kaggle datasets download -d shuyangli94/food-com-recipes-and-user-interactions`
3. Unzip the files into `data/raw/`.
4. Do **not** commit raw dataset files to Git (they are ignored via `.gitignore`).

Expected raw files (names may vary slightly by download):
- `RAW_recipes.csv`
- `RAW_interactions.csv` (optional for ranking; useful for analysis)

Processed outputs should be written to `data/processed/`.

Place the unzipped CSV at **`data/raw/RAW_recipes.csv`**, then from the repo root:

```bash
source .venv/bin/activate
PYTHONPATH=. python -m preprocessing.prepare_recipes
# → data/processed/recipes.jsonl (~231k recipes)
```

## Environment Setup

```bash
# Clone the repository (renamed from info376 → PantrySearch)
git clone https://github.com/ethan-kwan/PantrySearch.git
cd PantrySearch

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # macOS / Linux
# .venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt
# Optional for running the unit tests:
pip install pytest
```

### Streamlit (PantryPal)

From the **repository root**, with the venv activated and (for Food.com)  
`data/processed/recipes.jsonl` already built:

```bash
source .venv/bin/activate
streamlit run app/streamlit_app.py
```

The sidebar chooses **Food.com (processed)** when `data/processed/recipes.jsonl`
exists, or **Sample (development)** for the tiny synthetic corpus. First Food.com
load builds a cached inverted ingredient index (one-time); later searches reuse it.
Ethan's ranking demo remains at `app/dev_ranker_demo.py`.

### Evaluation (development package)

Final **development-only** metrics, judgments, ranking examples, and charts:

- Read: `evaluation/results/dev/README.md`
- Artifacts: `evaluation/results/dev/` (`final_dev_metrics.json`, labeled CSV, `charts/`)
- Rubric / judging: `evaluation/RUBRIC.md`, `evaluation/JUDGING_GUIDE.md`
- Formal queries: `evaluation/queries/dev_queries.json` (5), `test_queries.json` (10; **not scored**)

Re-score an already-labeled package (does not invent labels):

```bash
source .venv/bin/activate
PYTHONPATH=. python -m evaluation.score_judgments \
  --labeled evaluation/results/dev/judgments_dev_labeled.csv \
  --out-dir evaluation/results/dev
```

Blind export / combine tooling (dev only unless explicitly unlocked):  
`evaluation/judgment_export.py`, `evaluation/combine_judgments.py`.

### Tests

```bash
source .venv/bin/activate
pip install pytest   # if needed
PYTHONPATH=. python -m pytest tests/ -v
```

## Folder Structure

```
PantrySearch/
├── README.md
├── AGENTS.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/                 # Downloaded Food.com dataset (not committed)
│   ├── processed/           # recipes.jsonl from preprocessing (not committed)
│   └── sample/              # Tiny synthetic recipes + query templates (committed)
├── preprocessing/           # Andrew: load, clean, normalize, export JSONL
├── ranking/                 # Ethan: BM25 + ingredient-aware + corpus index
├── evaluation/              # Metrics, judgment workflow, results/dev package
├── app/                     # Momo: Streamlit search interface (PantryPal)
├── common/                  # Shared contracts, loader, normalization, search()
├── tests/                   # Unit tests (pantry_fit, metrics, judgments)
└── docs/                    # PROJECT_STATUS.md, DECISIONS.md, COURSE_CONTEXT.md
```

### Evaluation results (dev)

See `evaluation/results/dev/README.md` for the development-only comparison of BM25 vs ingredient-aware ranking, penalty-tie explanation, limitations, and presentation charts.

## Team Responsibilities

| Area | Responsibilities | Owner |
|------|------------------|-------|
| Preprocessing | Food.com download, cleaning, normalization, `data/processed/recipes.jsonl` | Andrew |
| BM25 ranking | Index construction and BM25 baseline retrieval | Ethan |
| Ingredient-aware ranking | Coverage / missing-ingredient scoring and ranking | Ethan |
| Evaluation | Metrics, experiments, plots; human-judgment eval protocol | Ethan |
| Search integration | Unified `common.interfaces.search` dispatcher | Ethan |
| Streamlit app | Search UI, result display, method comparison view | Momo |
| Report / presentation | LaTeX report and presentation coordination | Issy |
| Judgments / testing | Human relevance labels; manual testing | Everyone |

Shared contract: `common/interfaces.py`.  
Local parallel development without Food.com: `data/sample/recipes.jsonl` via `common.io.load_processed_recipes`.

## Git Collaboration

1. Clone the repo and work on a feature branch (do not push unfinished work directly to `main` without agreement).
2. Branch naming examples: `preprocessing-clean`, `ranking-bm25`, `eval-metrics`, `app-streamlit`.
3. Pull latest `main` before starting new work: `git pull origin main`.
4. Keep commits focused and descriptive.
5. Open a pull request (or request review) before merging into `main`.
6. Never commit large data files, virtual environments, or secrets.
7. If two people need the same file, coordinate first to avoid merge conflicts.

```bash
git checkout main
git pull origin main
git checkout -b your-feature-branch
# ... make changes ...
git add <files>
git commit -m "Short description of why the change was made"
git push -u origin your-feature-branch
```

## Deadlines

- **Presentation:** December 8, 2026
- **Final report:** December 10, 2026
