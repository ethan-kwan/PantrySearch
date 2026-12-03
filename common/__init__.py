"""Shared types and interfaces used across PantrySearch modules."""

from .interfaces import (
    RankingMethod,
    Recipe,
    SearchQuery,
    SearchResult,
    search,
)
from .io import (
    DEFAULT_PROCESSED_PATH,
    SAMPLE_RECIPES_PATH,
    load_processed_recipes,
)
from .normalization import (
    PANTRY_STAPLES,
    is_pantry_staple,
    non_staple_ingredients,
    normalize_ingredient,
    normalize_ingredients,
)
from .pantry_fit import (
    has_ingredient_overlap,
    normalized_unique_ingredients,
    pantry_fit,
)

__all__ = [
    "DEFAULT_PROCESSED_PATH",
    "PANTRY_STAPLES",
    "RankingMethod",
    "Recipe",
    "SAMPLE_RECIPES_PATH",
    "SearchQuery",
    "SearchResult",
    "has_ingredient_overlap",
    "is_pantry_staple",
    "load_processed_recipes",
    "non_staple_ingredients",
    "normalize_ingredient",
    "normalize_ingredients",
    "normalized_unique_ingredients",
    "pantry_fit",
    "search",
]
