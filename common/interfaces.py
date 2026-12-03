"""
Shared data formats and search function interface for PantrySearch.

Teammates should implement ranking and preprocessing against these contracts
so the Streamlit app and evaluation scripts can call a single search entry point.

Ownership:
- Andrew produces ``data/processed/recipes.jsonl`` (``Recipe`` per line)
- Ethan implements BM25 / ingredient-aware rankers and this ``search()`` dispatcher
- Momo's Streamlit UI calls ``search()``
- Both rankers must return the complete ``SearchResult`` schema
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
    """
    User query expressed as available pantry ingredients.

    MVP: use ``ingredients`` only. ``text`` is reserved and deferred
    (no free-text search in the Dec 8 MVP).
    """

    ingredients: list[str]
    text: Optional[str]


class SearchResult(TypedDict):
    """
    One ranked recipe returned by a search method.

    Required for **both** BM25 and ingredient-aware ranking so the UI and
    descriptive metrics can show pantry fit alongside the method score.
    """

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
    Unified search entry point (owned by Ethan).

    Parameters
    ----------
    query:
        Pantry ingredients (``text`` unused in MVP).
    method:
        ``"bm25"`` or ``"ingredient_aware"``.
    top_k:
        Maximum number of results to return.
    recipes:
        Optional in-memory recipes. If omitted, implementations should load
        via ``common.io.load_processed_recipes`` (processed or sample path).

    Returns
    -------
    list[SearchResult]
        Recipes sorted by descending score. Every result must include matched /
        missing ingredients and coverage, regardless of ranking method.
    """
    raise NotImplementedError(
        "Ethan: wire search() to ranking.bm25_ranker / "
        "ranking.ingredient_ranker once those modules are ready."
    )
