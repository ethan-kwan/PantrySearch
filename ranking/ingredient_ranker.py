"""
Custom ingredient-aware ranking for PantrySearch.

Responsibilities:
- Score recipes by pantry ingredient coverage
- Penalize missing required ingredients
- Return ranked results in the shared SearchResult format
"""

from __future__ import annotations

from common.interfaces import Recipe, SearchQuery, SearchResult


def coverage_score(query_ingredients: list[str], recipe_ingredients: list[str]) -> float:
    """Fraction of recipe ingredients covered by the user's pantry."""
    raise NotImplementedError("TODO: compute ingredient coverage")


def missing_ingredient_count(
    query_ingredients: list[str],
    recipe_ingredients: list[str],
) -> int:
    """Count recipe ingredients the user does not have."""
    raise NotImplementedError("TODO: count missing ingredients")


def rank_ingredient_aware(
    query: SearchQuery,
    recipes: list[Recipe],
    top_k: int = 10,
    coverage_weight: float = 1.0,
    missing_penalty: float = 1.0,
) -> list[SearchResult]:
    """
    Rank recipes by rewarding coverage and penalizing missing ingredients.

    Final score shape (to be finalized by the ranking owner):
        score = coverage_weight * coverage - missing_penalty * missing_count
    """
    raise NotImplementedError("TODO: implement ingredient-aware ranking")
