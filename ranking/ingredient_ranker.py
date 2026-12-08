"""
Custom ingredient-aware ranking for PantrySearch.

Owner: Ethan

Provisional score (defaults are starting points, not tuned on test queries):

    score = coverage_weight * coverage - missing_penalty * missing_count

Pantry-fit fields come from ``common.pantry_fit`` (same helpers as BM25).
"""

from __future__ import annotations

import heapq
from typing import Optional

from common.interfaces import Recipe, SearchQuery, SearchResult
from common.normalization import PANTRY_STAPLES
from common.pantry_fit import (
    has_ingredient_overlap,
    normalized_unique_ingredients,
    pantry_fit,
    pantry_fit_normalized,
)
from ranking.corpus_index import RecipeCorpusIndex, candidate_indices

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


def _score_terms(
    pantry: set[str],
    recipe_terms: list[str],
    coverage_weight: float,
    missing_penalty: float,
) -> float:
    """Score without allocating matched/missing lists (same formula as pantry_fit)."""
    n = len(recipe_terms)
    if n == 0:
        return 0.0
    available = 0
    missing_count = 0
    for ing in recipe_terms:
        in_pantry = ing in pantry
        in_staple = ing in PANTRY_STAPLES
        if in_pantry or in_staple:
            available += 1
        if not in_pantry and not in_staple:
            missing_count += 1
    coverage = available / n
    return coverage_weight * coverage - missing_penalty * missing_count


def rank_ingredient_aware(
    query: SearchQuery,
    recipes: list[Recipe],
    top_k: int = 10,
    coverage_weight: float = DEFAULT_COVERAGE_WEIGHT,
    missing_penalty: float = DEFAULT_MISSING_PENALTY,
    corpus_index: Optional[RecipeCorpusIndex] = None,
) -> list[SearchResult]:
    """
    Rank recipes by rewarding coverage and penalizing missing ingredients.

    Edge cases mirror BM25:
    - ``top_k <= 0``, empty/blank queries, empty corpora → ``[]``
    - recipes with zero pantry overlap are excluded
    - ties break by ascending ``recipe_id``

    Pass ``corpus_index`` (inverted ingredient postings) to avoid a full corpus
    scan. Ranking scores stay the same for overlapping recipes.
    """
    if top_k <= 0:
        return []

    pantry = normalized_unique_ingredients(list(query.get("ingredients") or []))
    if not pantry:
        return []

    if not recipes and corpus_index is None:
        return []

    pantry_set = set(pantry)

    if corpus_index is not None:
        # Score candidates lightly, keep only top_k, then fill SearchResult fields.
        # Tuple is (-score, recipe_id, index) so nsmallest ≈ highest score, then id.
        scored: list[tuple[float, str, int]] = []
        for index in candidate_indices(corpus_index, pantry):
            recipe_terms = corpus_index.ingredient_lists[index]
            if not recipe_terms:
                continue
            score = _score_terms(
                pantry_set, recipe_terms, coverage_weight, missing_penalty
            )
            scored.append((-score, corpus_index.recipe_ids[index], index))

        if not scored:
            return []

        top = heapq.nsmallest(top_k, scored)
        results: list[SearchResult] = []
        for neg_score, recipe_id, index in top:
            matched, missing, coverage = pantry_fit_normalized(
                pantry_set, corpus_index.ingredient_lists[index]
            )
            results.append(
                SearchResult(
                    recipe_id=recipe_id,
                    name=corpus_index.recipe_names[index],
                    score=float(-neg_score),
                    matched_ingredients=matched,
                    missing_ingredients=missing,
                    coverage=coverage,
                )
            )
        return results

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
        candidates.append(
            (
                score,
                recipe_id,
                SearchResult(
                    recipe_id=recipe_id,
                    name=str(recipe.get("name", "")),
                    score=float(score),
                    matched_ingredients=matched,
                    missing_ingredients=missing,
                    coverage=coverage,
                ),
            )
        )

    candidates.sort(key=lambda row: (-row[0], row[1]))
    return [row[2] for row in candidates[:top_k]]
