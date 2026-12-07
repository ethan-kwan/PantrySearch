"""Manually verifiable unit tests for evaluation metrics."""

from __future__ import annotations

from evaluation.metrics import (
    average_coverage,
    average_missing_ingredients,
    average_precision,
    mean_average_precision,
    precision_at_k,
)


def test_precision_at_5_manual_example() -> None:
    # ranks: R N R N R  → 3 relevant in top 5 → P@5 = 3/5
    relevances = [1, 0, 1, 0, 1, 1, 0]
    assert precision_at_k(relevances, k=5) == 0.6


def test_precision_at_k_fewer_than_k_still_divides_by_k() -> None:
    # only 3 results, 2 relevant → 2/5 = 0.4 (not 2/3)
    assert precision_at_k([1, 1, 0], k=5) == 0.4


def test_average_precision_manual_example() -> None:
    # ranks 1..5: R, N, R, N, N with R_total = 2 (both relevant retrieved)
    # P@1=1/1=1.0; P@3=2/3 → AP = (1.0 + 2/3) / 2 = 5/6
    relevances = [1, 0, 1, 0, 0]
    ap = average_precision(relevances, k=10, num_relevant=2)
    assert abs(ap - (1.0 + 2 / 3) / 2) < 1e-12


def test_average_precision_pooled_r_larger_than_retrieved() -> None:
    # System found 1 of 3 pooled relevant docs at rank 1 → AP = (1/1) / 3
    relevances = [1, 0, 0]
    ap = average_precision(relevances, k=10, num_relevant=3)
    assert abs(ap - (1.0 / 3)) < 1e-12


def test_average_precision_zero_relevant() -> None:
    assert average_precision([0, 0, 0], k=10, num_relevant=0) == 0.0


def test_mean_average_precision() -> None:
    # Query A: AP = 1.0 (single relevant at rank 1, R=1)
    # Query B: AP = 0.5 (relevant at rank 2 only among R=1 → P@2=1/2)
    maps = mean_average_precision(
        [[1, 0, 0], [0, 1, 0]],
        k=10,
        num_relevant_per_query=[1, 1],
    )
    assert abs(maps - (1.0 + 0.5) / 2) < 1e-12


def test_descriptive_coverage_and_missing() -> None:
    results = [
        {
            "recipe_id": "a",
            "name": "A",
            "score": 1.0,
            "matched_ingredients": ["x"],
            "missing_ingredients": ["y", "z"],
            "coverage": 0.5,
        },
        {
            "recipe_id": "b",
            "name": "B",
            "score": 0.5,
            "matched_ingredients": ["x", "y"],
            "missing_ingredients": [],
            "coverage": 1.0,
        },
    ]
    assert average_coverage(results) == 0.75  # type: ignore[arg-type]
    assert average_missing_ingredients(results) == 1.0  # type: ignore[arg-type]


def test_descriptive_metrics_empty() -> None:
    assert average_coverage([]) == 0.0
    assert average_missing_ingredients([]) == 0.0


if __name__ == "__main__":
    test_precision_at_5_manual_example()
    test_precision_at_k_fewer_than_k_still_divides_by_k()
    test_average_precision_manual_example()
    test_average_precision_pooled_r_larger_than_retrieved()
    test_average_precision_zero_relevant()
    test_mean_average_precision()
    test_descriptive_coverage_and_missing()
    test_descriptive_metrics_empty()
    print("OK metrics unit tests")
