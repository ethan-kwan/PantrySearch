"""
Load and preprocess Food.com recipe data into the shared Recipe JSONL format.

Owner: Andrew

Responsibilities:
- Read raw CSVs from ``data/raw/``
- Clean and normalize ingredients via ``common.normalization``
- Export ``data/processed/recipes.jsonl`` (one Recipe JSON object per line)

Note for Andrew: rankers use exact equality on normalized whole-ingredient
tokens (``"chicken"`` ≠ ``"chicken breast"``). Any aliasing or canonicalization
belongs in this preprocessing / ``common.normalization`` path, not in rankers.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from common.interfaces import Recipe
from common.normalization import normalize_ingredient as shared_normalize_ingredient

RAW_DIR = Path("data/raw")
PROCESSED_PATH = Path("data/processed/recipes.jsonl")


def load_raw_recipes(raw_path: Optional[Path] = None) -> list[Recipe]:
    """Load recipes from the raw Food.com CSV into Recipe dictionaries."""
    raise NotImplementedError("TODO (Andrew): load and parse RAW_recipes.csv")


def normalize_ingredient(ingredient: str) -> str:
    """Normalize using the shared project rules."""
    return shared_normalize_ingredient(ingredient)


def prepare_recipes(
    raw_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
) -> list[Recipe]:
    """Run preprocessing and write ``data/processed/recipes.jsonl``."""
    raise NotImplementedError(
        "TODO (Andrew): clean recipes and save JSONL to data/processed/recipes.jsonl"
    )
