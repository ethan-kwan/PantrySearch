# PantrySearch

Ingredient-aware recipe search engine for INFO 376 (Autumn 2026).

## Project Overview

PantrySearch helps users find recipes based on the ingredients they already have. We compare a traditional **BM25** keyword ranking baseline against a **custom ingredient-aware ranking** method that rewards ingredient coverage and penalizes missing ingredients.

**Research question:** Does ingredient-aware ranking improve recipe search quality over BM25 when users query with available pantry ingredients?

**Dataset:** [Food.com Recipes and Interactions](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions) (231,637 recipes).

**Evaluation metrics:**
- Precision@5
- MAP@10
- Average ingredient coverage
- Average missing ingredient count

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

## Environment Setup

```bash
# Clone the repository
git clone https://github.com/ethan-kwan/info376.git
cd info376

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # macOS / Linux
# .venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt
```

Run the Streamlit app (once implemented):

```bash
streamlit run app/streamlit_app.py
```

## Folder Structure

```
info376/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/                 # Downloaded dataset (not committed)
│   └── processed/           # Cleaned / intermediate outputs (not committed)
├── preprocessing/           # Load, clean, and normalize recipe data
├── ranking/                 # BM25 baseline + ingredient-aware ranker
├── evaluation/              # Precision@k, MAP, coverage, missing-ingredient metrics
├── app/                     # Streamlit search interface
└── common/                  # Shared data formats and search interfaces
```

## Team Responsibilities

Assign names when roles are finalized. Suggested ownership for parallel work:

| Area | Responsibilities | Owner |
|------|------------------|-------|
| Preprocessing | Dataset loading, cleaning, ingredient normalization, processed exports | _Unassigned_ |
| BM25 ranking | Index construction and BM25 baseline retrieval | _Unassigned_ |
| Ingredient-aware ranking | Coverage/missing-ingredient scoring and ranking logic | _Unassigned_ |
| Evaluation | Metric implementations, experiment scripts, result plots | _Unassigned_ |
| Streamlit app | Search UI, result display, method comparison view | _Unassigned_ |
| Integration / docs | Interfaces, README upkeep, final report coordination | _Unassigned_ |

Shared contract for integration: see `common/interfaces.py`.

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
