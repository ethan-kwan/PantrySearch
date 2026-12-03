"""
BM25 keyword ranking baseline for PantrySearch.

Owner: Ethan

Each recipe is a BM25 document whose tokens are normalized ingredient strings
(multi-word ingredients stay as one token, e.g. ``"green onion"``). Each query
is a normalized pantry ingredient list. Scores use ``rank_bm25.BM25Okapi`` with
course-aligned defaults ``k1=1.5``, ``b=0.75``.

Matched / missing ingredients and coverage come from ``common.pantry_fit`` so
they match the ingredient-aware ranker exactly.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from rank_bm25 import BM25Okapi

from common.interfaces import Recipe, SearchQuery, SearchResult
from common.pantry_fit import (
    has_ingredient_overlap,
    normalized_unique_ingredients,
    pantry_fit,
)

# Lecture 05 / Assignment 2 style Okapi parameters (rank-bm25 defaults).
DEFAULT_K1 = 1.5
DEFAULT_B = 0.75


@dataclass
class BM25RecipeIndex:
    """Reusable BM25 structures aligned with a recipe list."""

    recipes: list[Recipe]
    documents: list[list[str]]
    model: BM25Okapi


def recipe_document_tokens(recipe: Recipe) -> list[str]:
    """
    Represent one recipe as a BM25 document.

    Tokens are normalized full ingredient strings (not split on whitespace),
    so ``"chicken breast"`` remains a single term.
    """
    return normalized_unique_ingredients(list(recipe.get("ingredients", [])))


def query_tokens(query: SearchQuery) -> list[str]:
    """Represent a pantry query as BM25 query terms (unique, normalized)."""
    return normalized_unique_ingredients(list(query.get("ingredients") or []))


def build_bm25_index(
    recipes: list[Recipe],
    k1: float = DEFAULT_K1,
    b: float = DEFAULT_B,
) -> Optional[BM25RecipeIndex]:
    """
    Construct a reusable BM25Okapi index over recipe ingredient documents.

    Returns ``None`` when there are no indexable recipes (empty corpus or every
    recipe has no usable ingredients after normalization).
    """
    documents: list[list[str]] = []
    kept_recipes: list[Recipe] = []
    for recipe in recipes:
        tokens = recipe_document_tokens(recipe)
        if not tokens:
            continue
        documents.append(tokens)
        kept_recipes.append(recipe)

    if not documents:
        return None

    model = BM25Okapi(documents, k1=k1, b=b)
    return BM25RecipeIndex(recipes=kept_recipes, documents=documents, model=model)


def rank_bm25(
    query: SearchQuery,
    recipes: list[Recipe],
    top_k: int = 10,
    index: Optional[BM25RecipeIndex] = None,
) -> list[SearchResult]:
    """
    Rank recipes with BM25 and return top_k complete SearchResult items.

    Edge cases:
    - ``top_k <= 0``, empty/blank queries, empty corpora → ``[]``
    - recipes with zero overlap against the query pantry are excluded
    - ties break by ascending ``recipe_id`` for deterministic ordering

    Pass a prebuilt ``index`` from ``build_bm25_index`` to avoid rebuilding.
    """
    if top_k <= 0:
        return []

    tokens = query_tokens(query)
    if not tokens:
        return []

    if not recipes and index is None:
        return []

    active_index = index if index is not None else build_bm25_index(recipes)
    if active_index is None or not active_index.recipes:
        return []

    pantry_list = tokens
    scores = active_index.model.get_scores(tokens)

    candidates: list[tuple[float, str, int]] = []
    for i, recipe in enumerate(active_index.recipes):
        recipe_ings = list(recipe.get("ingredients", []))
        if not has_ingredient_overlap(pantry_list, recipe_ings):
            continue
        score = float(scores[i])
        recipe_id = str(recipe.get("recipe_id", ""))
        candidates.append((score, recipe_id, i))

    candidates.sort(key=lambda row: (-row[0], row[1]))

    results: list[SearchResult] = []
    for score, _recipe_id, i in candidates[:top_k]:
        recipe = active_index.recipes[i]
        matched, missing, coverage = pantry_fit(
            pantry_list,
            list(recipe.get("ingredients", [])),
        )
        results.append(
            SearchResult(
                recipe_id=str(recipe.get("recipe_id", "")),
                name=str(recipe.get("name", "")),
                score=score,
                matched_ingredients=matched,
                missing_ingredients=missing,
                coverage=coverage,
            )
        )
    return results
