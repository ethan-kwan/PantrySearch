"""
BM25 keyword ranking baseline for PantrySearch.

Owner: Ethan

Responsibilities:
- Build a BM25 index over recipe fields (ingredient-focused for MVP)
- Rank recipes for a SearchQuery
- Return the **complete** SearchResult schema, including matched/missing
  ingredients and coverage (use ``common.normalization``)
"""

from __future__ import annotations

from typing import Optional

from common.interfaces import Recipe, SearchQuery, SearchResult


def build_bm25_index(recipes: list[Recipe]) -> object:
    """Construct a BM25 index from the processed recipe collection."""
    raise NotImplementedError("TODO (Ethan): build BM25 index with rank-bm25")


def rank_bm25(
    query: SearchQuery,
    recipes: list[Recipe],
    top_k: int = 10,
    index: Optional[object] = None,
) -> list[SearchResult]:
    """
    Rank recipes with BM25 and return top_k complete SearchResult items.

    MVP queries use ``query['ingredients']`` only (no free-text).
    """
    raise NotImplementedError("TODO (Ethan): implement BM25 ranking")
