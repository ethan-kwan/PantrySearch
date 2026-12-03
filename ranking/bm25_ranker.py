"""
BM25 keyword ranking baseline for PantrySearch.

Responsibilities:
- Build a BM25 index over recipe text / ingredients
- Rank recipes for a SearchQuery using traditional BM25 scores
- Return results in the shared SearchResult format
"""

from __future__ import annotations

from typing import Optional

from common.interfaces import Recipe, SearchQuery, SearchResult


def build_bm25_index(recipes: list[Recipe]) -> object:
    """Construct a BM25 index from the processed recipe collection."""
    raise NotImplementedError("TODO: build BM25 index with rank-bm25")


def rank_bm25(
    query: SearchQuery,
    recipes: list[Recipe],
    top_k: int = 10,
    index: Optional[object] = None,
) -> list[SearchResult]:
    """Rank recipes with BM25 and return the top_k SearchResult items."""
    raise NotImplementedError("TODO: implement BM25 ranking")
