"""
Evaluation metrics for comparing BM25 and ingredient-aware ranking.

Responsibilities:
- Precision@k and MAP@k over labeled or pseudo-relevance judgments
- Average ingredient coverage across retrieved results
- Average missing ingredient count across retrieved results
- Helpers to summarize and plot method comparisons
"""

from __future__ import annotations

from typing import Iterable, Sequence

from common.interfaces import SearchResult


def precision_at_k(relevances: Sequence[int], k: int = 5) -> float:
    """Compute Precision@k from a binary relevance list (1 = relevant)."""
    raise NotImplementedError("TODO: implement Precision@k")


def average_precision(relevances: Sequence[int], k: int = 10) -> float:
    """Compute average precision truncated at k (building block for MAP@k)."""
    raise NotImplementedError("TODO: implement average precision")


def mean_average_precision(
    all_relevances: Iterable[Sequence[int]],
    k: int = 10,
) -> float:
    """Compute MAP@k across multiple queries."""
    raise NotImplementedError("TODO: implement MAP@k")


def average_coverage(results: Sequence[SearchResult]) -> float:
    """Mean ingredient coverage over a ranked result list."""
    raise NotImplementedError("TODO: average SearchResult.coverage values")


def average_missing_ingredients(results: Sequence[SearchResult]) -> float:
    """Mean number of missing ingredients over a ranked result list."""
    raise NotImplementedError("TODO: average len(missing_ingredients)")
