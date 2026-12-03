"""
BM25 keyword ranking baseline for PantrySearch.

Owner: Ethan

Each recipe is a BM25 document whose tokens are normalized ingredient strings
(multi-word ingredients stay as one token, e.g. ``"green onion"``). Each query
is a normalized pantry ingredient list. Scores use ``rank_bm25.BM25Okapi`` with
course-aligned defaults ``k1=1.5``, ``b=0.75``.

Matched / missing ingredients and coverage are computed separately from the
BM25 score so Streamlit and descriptive metrics stay consistent across methods.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from rank_bm25 import BM25Okapi

from common.interfaces import Recipe, SearchQuery, SearchResult
from common.normalization import PANTRY_STAPLES, normalize_ingredients

# Lecture 05 / Assignment 2 style Okapi parameters (rank-bm25 defaults).
DEFAULT_K1 = 1.5
DEFAULT_B = 0.75


@dataclass
class BM25RecipeIndex:
    """Reusable BM25 structures aligned with a recipe list."""

    recipes: list[Recipe]
    documents: list[list[str]]
    model: BM25Okapi


def _unique_preserve_order(items: list[str]) -> list[str]:
    """Drop duplicates while keeping first-seen order."""
    return list(dict.fromkeys(items))


def recipe_document_tokens(recipe: Recipe) -> list[str]:
    """
    Represent one recipe as a BM25 document.

    Tokens are normalized full ingredient strings (not split on whitespace),
    so ``"chicken breast"`` remains a single term.
    """
    return _unique_preserve_order(normalize_ingredients(list(recipe.get("ingredients", []))))


def query_tokens(query: SearchQuery) -> list[str]:
    """Represent a pantry query as BM25 query terms (unique, normalized)."""
    return _unique_preserve_order(normalize_ingredients(list(query.get("ingredients") or [])))


def pantry_fit(
    pantry_ingredients: list[str],
    recipe_ingredients: list[str],
) -> tuple[list[str], list[str], float]:
    """
    Compute matched / missing ingredients and coverage independently of BM25.

    - matched: recipe ingredients present in the pantry
    - missing: non-staple recipe ingredients absent from the pantry
    - coverage: |matched| / |unique recipe ingredients| (0 if recipe empty)
    """
    pantry = set(normalize_ingredients(pantry_ingredients))
    recipe_terms = _unique_preserve_order(normalize_ingredients(recipe_ingredients))
    matched = [ing for ing in recipe_terms if ing in pantry]
    missing = [
        ing for ing in recipe_terms if ing not in pantry and ing not in PANTRY_STAPLES
    ]
    coverage = (len(matched) / len(recipe_terms)) if recipe_terms else 0.0
    return matched, missing, coverage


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
    pantry_set = set(tokens)
    scores = active_index.model.get_scores(tokens)

    candidates: list[tuple[float, str, int]] = []
    for i, recipe in enumerate(active_index.recipes):
        doc_terms = active_index.documents[i]
        if not pantry_set.intersection(doc_terms):
            continue
        score = float(scores[i])
        recipe_id = str(recipe.get("recipe_id", ""))
        candidates.append((score, recipe_id, i))

    # Descending BM25 score; ascending recipe_id for stable ties.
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
