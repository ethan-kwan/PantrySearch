"""
Shared data formats and search function interface for PantrySearch.

Teammates should implement ranking and preprocessing against these contracts
so the Streamlit app and evaluation scripts can call a single search entry point.
"""

from __future__ import annotations

from typing import Literal, Optional, TypedDict

RankingMethod = Literal["bm25", "ingredient_aware"]


class Recipe(TypedDict):
    """Canonical recipe representation used across modules."""

    recipe_id: str
    name: str
    ingredients: list[str]
    instructions: str
    minutes: Optional[int]
    tags: list[str]


class SearchQuery(TypedDict):
    """User query expressed as available pantry ingredients (and optional text)."""

    ingredients: list[str]
    text: Optional[str]


class SearchResult(TypedDict):
    """One ranked recipe returned by a search method."""

    recipe_id: str
    name: str
    score: float
    matched_ingredients: list[str]
    missing_ingredients: list[str]
    coverage: float


def search(
    query: SearchQuery,
    method: RankingMethod = "ingredient_aware",
    top_k: int = 10,
    recipes: Optional[list[Recipe]] = None,
) -> list[SearchResult]:
    """
    Shared search entry point for the app and evaluation code.

    Parameters
    ----------
    query:
        Ingredients (and optional free-text) provided by the user.
    method:
        Ranking strategy to use: ``"bm25"`` or ``"ingredient_aware"``.
    top_k:
        Maximum number of results to return.
    recipes:
        Optional in-memory recipe collection. If omitted, implementations may
        load from ``data/processed/``.

    Returns
    -------
    list[SearchResult]
        Recipes sorted by descending score.

    Notes
    -----
    This is a placeholder contract only. Ranking teammates should replace the
    body by dispatching to ``ranking.bm25_ranker`` or
    ``ranking.ingredient_ranker``.
    """
    raise NotImplementedError(
        "Implement search() by wiring ranking.bm25_ranker / "
        "ranking.ingredient_ranker once those modules are ready."
    )
