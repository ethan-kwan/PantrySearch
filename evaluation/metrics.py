"""
Evaluation metrics for comparing BM25 and ingredient-aware ranking.

Owner: Ethan

Primary IR metrics (human judgments):
- Precision@5
- Average Precision@10 (AP@10)
- MAP@10

Descriptive pantry-fit metrics (not relevance labels):
- Average ingredient coverage
- Average missing ingredient count

AP / MAP follow the INFO 376 Lec09 style::

    AP = (1/R) Σ_i P(i) · rel(i)

where the sum is over ranks in the truncated list and ``R`` is the number of
relevant documents for the query. For PantrySearch we use **pooled** human
judgments: ``R`` is the count of unique recipes labeled relevant for that
query across the judgment sheet (not only those returned by one system).

Fewer than ``k`` retrieved results:
- Precision@k still divides by ``k`` (cutoff precision).
- AP@k only scores the ranks that exist; missing ranks contribute nothing to
  the numerator, while ``R`` stays the full pooled relevant count.
"""

from __future__ import annotations

from typing import Iterable, Optional, Sequence

from common.interfaces import SearchResult


def precision_at_k(relevances: Sequence[int], k: int = 5) -> float:
    """
    Precision@k from a binary relevance list in rank order (1 = relevant).

    Uses the first ``min(len(relevances), k)`` judgments. The denominator is
    always ``k``, even if fewer than ``k`` results were retrieved.
    """
    if k <= 0:
        return 0.0
    window = list(relevances)[:k]
    hits = sum(1 for value in window if int(value) == 1)
    return hits / k


def average_precision(
    relevances: Sequence[int],
    k: int = 10,
    *,
    num_relevant: Optional[int] = None,
) -> float:
    """
    Average Precision truncated at ``k`` (AP@k).

    Parameters
    ----------
    relevances:
        Binary relevance labels in rank order for one system's retrieved list.
    k:
        Cutoff (default 10).
    num_relevant:
        Pooled relevant count ``R`` for the query. If omitted, defaults to the
        number of relevant items appearing in ``relevances`` (system-only ``R``,
        which understates misses when using a pooled sheet — prefer passing the
        pooled value for final evaluation).

    Returns
    -------
    float
        AP@k in ``[0, 1]``. Returns ``0.0`` when ``R == 0``.
    """
    if k <= 0:
        return 0.0

    ranked = [int(value) for value in list(relevances)[:k]]
    if num_relevant is None:
        # Fallback for unit tests / single-list demos only.
        r_total = sum(1 for value in relevances if int(value) == 1)
    else:
        r_total = int(num_relevant)

    if r_total <= 0:
        return 0.0

    ap_sum = 0.0
    hit_count = 0
    for index, label in enumerate(ranked, start=1):
        if label == 1:
            hit_count += 1
            precision_at_i = hit_count / index
            ap_sum += precision_at_i

    return ap_sum / r_total


def mean_average_precision(
    all_relevances: Iterable[Sequence[int]],
    k: int = 10,
    *,
    num_relevant_per_query: Optional[Sequence[Optional[int]]] = None,
) -> float:
    """
    MAP@k: mean of AP@k over queries.

    ``num_relevant_per_query`` (optional) supplies pooled ``R`` per query in the
    same order as ``all_relevances``.
    """
    relevances_list = list(all_relevances)
    if not relevances_list:
        return 0.0

    if num_relevant_per_query is None:
        scores = [average_precision(rel, k=k) for rel in relevances_list]
    else:
        if len(num_relevant_per_query) != len(relevances_list):
            raise ValueError(
                "num_relevant_per_query must align with all_relevances"
            )
        scores = [
            average_precision(rel, k=k, num_relevant=r_count)
            for rel, r_count in zip(relevances_list, num_relevant_per_query)
        ]
    return sum(scores) / len(scores)


def average_coverage(results: Sequence[SearchResult]) -> float:
    """Mean ``SearchResult.coverage`` over a ranked list (descriptive)."""
    if not results:
        return 0.0
    return sum(float(item["coverage"]) for item in results) / len(results)


def average_missing_ingredients(results: Sequence[SearchResult]) -> float:
    """Mean missing-ingredient count over a ranked list (descriptive)."""
    if not results:
        return 0.0
    return sum(len(item["missing_ingredients"]) for item in results) / len(results)
