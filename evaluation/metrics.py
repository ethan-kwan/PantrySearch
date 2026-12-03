"""
Evaluation metrics for comparing BM25 and ingredient-aware ranking.

Owner: Ethan

Responsibilities:
- Precision@k and MAP@k over **human** relevance judgments
- Average ingredient coverage / missing-ingredient count (descriptive only)
- Keep weight tuning on dev queries; report finals on held-out test queries

Do not use ingredient-coverage thresholds as primary ground truth for P@5/MAP@10.
"""

from __future__ import annotations

from typing import Iterable, Sequence

from common.interfaces import SearchResult


def precision_at_k(relevances: Sequence[int], k: int = 5) -> float:
    """Compute Precision@k from a binary human-relevance list (1 = relevant)."""
    raise NotImplementedError("TODO (Ethan): implement Precision@k")


def average_precision(relevances: Sequence[int], k: int = 10) -> float:
    """Compute average precision truncated at k (building block for MAP@k)."""
    raise NotImplementedError("TODO (Ethan): implement average precision")


def mean_average_precision(
    all_relevances: Iterable[Sequence[int]],
    k: int = 10,
) -> float:
    """Compute MAP@k across multiple queries with human judgments."""
    raise NotImplementedError("TODO (Ethan): implement MAP@k")


def average_coverage(results: Sequence[SearchResult]) -> float:
    """Mean ingredient coverage over a ranked result list (descriptive metric)."""
    raise NotImplementedError("TODO (Ethan): average SearchResult.coverage values")


def average_missing_ingredients(results: Sequence[SearchResult]) -> float:
    """Mean missing-ingredient count over a ranked result list (descriptive)."""
    raise NotImplementedError("TODO (Ethan): average len(missing_ingredients)")
