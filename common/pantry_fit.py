"""
Shared pantry-fit calculations for BM25 and ingredient-aware ranking.

Both rankers must use these helpers so matched / missing / coverage stay
identical for the same pantry + recipe pair.

Matching rule (MVP): after ``normalize_ingredient``, comparison is **exact
string equality** on the full ingredient token. Multi-word items stay atomic
(``"chicken breast"``). Query ``"chicken"`` does **not** match
``"chicken breast"``. Alias / hierarchical matching should be coordinated with
Andrew in preprocessing — do not fork extra normalizers in the rankers.
"""

from __future__ import annotations

from typing import Iterable

from common.normalization import PANTRY_STAPLES, normalize_ingredients


def unique_preserve_order(items: Iterable[str]) -> list[str]:
    """Drop duplicates while keeping first-seen order."""
    return list(dict.fromkeys(items))


def normalized_unique_ingredients(ingredients: list[str] | None) -> list[str]:
    """Normalize ingredients and deduplicate, preserving order."""
    return unique_preserve_order(normalize_ingredients(list(ingredients or [])))


def pantry_fit_normalized(
    pantry: set[str],
    recipe_terms: list[str],
) -> tuple[list[str], list[str], float]:
    """
    Same matched / missing / coverage rules as ``pantry_fit``, but assumes
    inputs are already normalized unique tokens (avoids repeat normalization).
    """
    matched = [ing for ing in recipe_terms if ing in pantry]
    missing = [
        ing for ing in recipe_terms if ing not in pantry and ing not in PANTRY_STAPLES
    ]
    available_count = sum(
        1 for ing in recipe_terms if ing in pantry or ing in PANTRY_STAPLES
    )
    coverage = (available_count / len(recipe_terms)) if recipe_terms else 0.0
    return matched, missing, coverage


def pantry_fit(
    pantry_ingredients: list[str],
    recipe_ingredients: list[str],
) -> tuple[list[str], list[str], float]:
    """
    Compute matched ingredients, missing ingredients, and coverage.

    Definitions (shared by both rankers):
    - matched: unique normalized recipe ingredients present in the typed pantry
    - missing: unique normalized **non-staple** recipe ingredients absent
      from the pantry (assumed staples come from ``PANTRY_STAPLES``)
    - coverage: fraction of unique recipe ingredients treated as available,
      where available = in pantry **or** assumed pantry staple.
      Invariant: if ``missing`` is empty, coverage is ``1.0`` (when the recipe
      has at least one ingredient).
    """
    pantry = set(normalized_unique_ingredients(pantry_ingredients))
    recipe_terms = normalized_unique_ingredients(recipe_ingredients)
    return pantry_fit_normalized(pantry, recipe_terms)


def has_ingredient_overlap(
    pantry_ingredients: list[str],
    recipe_ingredients: list[str],
) -> bool:
    """True if pantry and recipe share at least one normalized ingredient token."""
    pantry = set(normalized_unique_ingredients(pantry_ingredients))
    recipe_terms = normalized_unique_ingredients(recipe_ingredients)
    return bool(pantry.intersection(recipe_terms))
