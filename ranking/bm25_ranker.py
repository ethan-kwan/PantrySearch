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
    pantry_fit_normalized,
)
from ranking.corpus_index import RecipeCorpusIndex

# Lecture 05 / Assignment 2 style Okapi parameters (rank-bm25 defaults).
DEFAULT_K1 = 1.5
DEFAULT_B = 0.75


@dataclass
class BM25RecipeIndex:
    """Reusable BM25 structures aligned with a recipe list."""

    recipes: list[Recipe]
    documents: list[list[str]]
    model: BM25Okapi
    # Optional inverted index over the same recipe order for fast candidates.
    postings: Optional[dict[str, list[int]]] = None
    ingredient_lists: Optional[list[list[str]]] = None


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
    postings: dict[str, list[int]] = {}
    for index, tokens in enumerate(documents):
        for term in set(tokens):
            postings.setdefault(term, []).append(index)
    return BM25RecipeIndex(
        recipes=kept_recipes,
        documents=documents,
        model=model,
        postings=postings,
        ingredient_lists=documents,
    )


def rank_bm25(
    query: SearchQuery,
    recipes: list[Recipe],
    top_k: int = 10,
    index: Optional[BM25RecipeIndex] = None,
    corpus_index: Optional[RecipeCorpusIndex] = None,
) -> list[SearchResult]:
    """
    Rank recipes with BM25 and return top_k complete SearchResult items.

    Edge cases:
    - ``top_k <= 0``, empty/blank queries, empty corpora → ``[]``
    - recipes with zero overlap against the query pantry are excluded
    - ties break by ascending ``recipe_id`` for deterministic ordering

    Pass a prebuilt ``index`` from ``build_bm25_index`` to avoid rebuilding.
    ``corpus_index`` is accepted for API symmetry with ingredient-aware search;
    BM25 uses postings on its own index when available.
    """
    del corpus_index  # BM25 uses its own aligned postings.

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

    if active_index.postings:
        candidate_ids: set[int] = set()
        for term in tokens:
            candidate_ids.update(active_index.postings.get(term, []))
        doc_ids = sorted(candidate_ids)
    else:
        doc_ids = []
        for i, recipe in enumerate(active_index.recipes):
            recipe_ings = list(recipe.get("ingredients", []))
            if has_ingredient_overlap(pantry_list, recipe_ings):
                doc_ids.append(i)

    if not doc_ids:
        return []

    # Score only overlapping candidates (same ranking among those recipes).
    if hasattr(active_index.model, "get_batch_scores"):
        batch_scores = active_index.model.get_batch_scores(tokens, doc_ids)
        scored = [
            (float(batch_scores[pos]), str(active_index.recipes[i].get("recipe_id", "")), i)
            for pos, i in enumerate(doc_ids)
        ]
    else:
        all_scores = active_index.model.get_scores(tokens)
        scored = [
            (float(all_scores[i]), str(active_index.recipes[i].get("recipe_id", "")), i)
            for i in doc_ids
        ]

    scored.sort(key=lambda row: (-row[0], row[1]))

    results: list[SearchResult] = []
    for score, _recipe_id, i in scored[:top_k]:
        recipe = active_index.recipes[i]
        if active_index.ingredient_lists is not None:
            matched, missing, coverage = pantry_fit_normalized(
                pantry_set, active_index.ingredient_lists[i]
            )
        else:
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
