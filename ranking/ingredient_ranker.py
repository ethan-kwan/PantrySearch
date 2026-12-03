"""
Custom ingredient-aware ranking for PantrySearch.

Owner: Ethan

Provisional score (defaults are starting points, not tuned on test queries):

    score = coverage_weight * coverage - missing_penalty * missing_count

Pantry-fit fields come from ``common.pantry_fit`` (same helpers as BM25).
"""

from __future__ import annotations

from common.interfaces import Recipe, SearchQuery, SearchResult
from common.pantry_fit import (
    has_ingredient_overlap,
    normalized_unique_ingredients,
    pantry_fit,
)

# Provisional defaults — tune later on **dev** queries only (see D17).
DEFAULT_COVERAGE_WEIGHT = 1.0
DEFAULT_MISSING_PENALTY = 0.15


def coverage_score(query_ingredients: list[str], recipe_ingredients: list[str]) -> float:
    """Fraction of recipe ingredients covered by the user's pantry."""
    _matched, _missing, coverage = pantry_fit(query_ingredients, recipe_ingredients)
    return coverage


def missing_ingredient_count(
    query_ingredients: list[str],
    recipe_ingredients: list[str],
) -> int:
    """Count non-staple recipe ingredients the user does not have."""
    _matched, missing, _coverage = pantry_fit(query_ingredients, recipe_ingredients)
    return len(missing)


def ingredient_aware_score(
    coverage: float,
    missing_count: int,
    coverage_weight: float = DEFAULT_COVERAGE_WEIGHT,
    missing_penalty: float = DEFAULT_MISSING_PENALTY,
) -> float:
    """Apply the provisional weighted coverage / missing formula."""
    return coverage_weight * coverage - missing_penalty * missing_count


def rank_ingredient_aware(
    query: SearchQuery,
    recipes: list[Recipe],
    top_k: int = 10,
    coverage_weight: float = DEFAULT_COVERAGE_WEIGHT,
    missing_penalty: float = DEFAULT_MISSING_PENALTY,
) -> list[SearchResult]:
    """
    Rank recipes by rewarding coverage and penalizing missing ingredients.

    Edge cases mirror BM25:
    - ``top_k <= 0``, empty/blank queries, empty corpora → ``[]``
    - recipes with zero pantry overlap are excluded
    - ties break by ascending ``recipe_id``
    """
    if top_k <= 0:
        return []

    pantry = normalized_unique_ingredients(list(query.get("ingredients") or []))
    if not pantry:
        return []

    if not recipes:
        return []

    candidates: list[tuple[float, str, SearchResult]] = []
    for recipe in recipes:
        recipe_ings = list(recipe.get("ingredients", []))
        if not has_ingredient_overlap(pantry, recipe_ings):
            continue

        matched, missing, coverage = pantry_fit(pantry, recipe_ings)
        score = ingredient_aware_score(
            coverage,
            len(missing),
            coverage_weight=coverage_weight,
            missing_penalty=missing_penalty,
        )
        recipe_id = str(recipe.get("recipe_id", ""))
        result = SearchResult(
            recipe_id=recipe_id,
            name=str(recipe.get("name", "")),
            score=float(score),
            matched_ingredients=matched,
            missing_ingredients=missing,
            coverage=coverage,
        )
        candidates.append((score, recipe_id, result))

    candidates.sort(key=lambda row: (-row[0], row[1]))
    return [row[2] for row in candidates[:top_k]]
