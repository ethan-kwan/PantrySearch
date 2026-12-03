"""Shared types and interfaces used across PantrySearch modules."""

from .interfaces import (
    RankingMethod,
    Recipe,
    SearchQuery,
    SearchResult,
    search,
)

__all__ = [
    "RankingMethod",
    "Recipe",
    "SearchQuery",
    "SearchResult",
    "search",
]
