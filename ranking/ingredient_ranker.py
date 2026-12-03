"""
Custom ingredient-aware ranking for PantrySearch.

Owner: Ethan

Responsibilities:
- Score recipes by pantry ingredient coverage (shared normalization/staples)
- Penalize missing non-staple ingredients
- Return the **complete** SearchResult schema
"""

from __future__ import annotations

from common.interfaces import Recipe, SearchQuery, SearchResult


def coverage_score(query_ingredients: list[str], recipe_ingredients: list[str]) -> float:
    """Fraction of recipe ingredients covered by the user's pantry."""
    raise NotImplementedError("TODO (Ethan): compute ingredient coverage")


def missing_ingredient_count(
    query_ingredients: list[str],
    recipe_ingredients: list[str],
) -> int:
    """Count non-staple recipe ingredients the user does not have."""
    raise NotImplementedError("TODO (Ethan): count missing ingredients")


def rank_ingredient_aware(
    query: SearchQuery,
    recipes: list[Recipe],
    top_k: int = 10,
    coverage_weight: float = 1.0,
    missing_penalty: float = 1.0,
) -> list[SearchResult]:
    """
    Rank recipes by rewarding coverage and penalizing missing ingredients.

    Provisional score (tune weights on **dev** queries only):
        score = coverage_weight * coverage - missing_penalty * missing_count

    MVP queries use ``query['ingredients']`` only (no free-text).
    """
    raise NotImplementedError("TODO (Ethan): implement ingredient-aware ranking")
