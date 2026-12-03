"""
Shared recipe I/O helpers for PantrySearch.

Processed corpus path (Andrew / production): ``data/processed/recipes.jsonl``
Synthetic sample path (local parallel work): ``data/sample/recipes.jsonl``
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional, Union

from common.interfaces import Recipe

PathLike = Union[str, Path]

DEFAULT_PROCESSED_PATH = Path("data/processed/recipes.jsonl")
SAMPLE_RECIPES_PATH = Path("data/sample/recipes.jsonl")


def load_processed_recipes(path: Optional[PathLike] = None) -> list[Recipe]:
    """
    Load recipes from a JSONL file of ``Recipe`` objects.

    Parameters
    ----------
    path:
        JSONL path. Defaults to ``data/processed/recipes.jsonl``.
        Pass ``data/sample/recipes.jsonl`` (or ``SAMPLE_RECIPES_PATH``) for
        local development without the Food.com export.
    """
    recipe_path = Path(path) if path is not None else DEFAULT_PROCESSED_PATH
    if not recipe_path.exists():
        raise FileNotFoundError(
            f"Recipe file not found: {recipe_path}. "
            "Andrew's preprocessing should write data/processed/recipes.jsonl. "
            "For local work, use data/sample/recipes.jsonl."
        )

    recipes: list[Recipe] = []
    with recipe_path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON on line {line_number} of {recipe_path}"
                ) from exc
            recipes.append(record)  # type: ignore[arg-type]
    return recipes
