# Sample data (committed)

Tiny synthetic corpus so ranking, evaluation, and Streamlit can proceed before Food.com preprocessing is ready.

| File | Purpose |
|------|---------|
| `recipes.jsonl` | Synthetic `Recipe` records |
| `dev_queries.json` | Development queries for weight tuning |
| `test_queries.json` | Held-out queries for final metrics |
| `judgments_template.json` | Example human relevance judgment records |

Load recipes:

```python
from common.io import SAMPLE_RECIPES_PATH, load_processed_recipes

recipes = load_processed_recipes(SAMPLE_RECIPES_PATH)
```

Production path after Andrew's preprocessing: `data/processed/recipes.jsonl`.
