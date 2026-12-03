"""
Load and preprocess Food.com recipe data into the shared Recipe format.

Responsibilities:
- Read raw CSVs from ``data/raw/``
- Clean and normalize ingredient strings
- Export processed recipes to ``data/processed/``
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from common.interfaces import Recipe

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")


def load_raw_recipes(raw_path: Optional[Path] = None) -> list[Recipe]:
    """Load recipes from the raw Food.com CSV into Recipe dictionaries."""
    raise NotImplementedError("TODO: load and parse RAW_recipes.csv")


def normalize_ingredient(ingredient: str) -> str:
    """Normalize a single ingredient string (lowercase, strip units/noise)."""
    raise NotImplementedError("TODO: implement ingredient normalization")


def prepare_recipes(
    raw_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
) -> list[Recipe]:
    """Run the full preprocessing pipeline and write processed recipes to disk."""
    raise NotImplementedError("TODO: clean recipes and save to data/processed/")
