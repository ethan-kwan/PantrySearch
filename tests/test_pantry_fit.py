"""Unit checks for shared pantry-fit coverage / missing consistency."""

from __future__ import annotations

from common.pantry_fit import pantry_fit


def test_zero_missing_implies_full_coverage_with_staples() -> None:
    """Staples count as available, so no missing ⇒ 100% coverage."""
    pantry = ["garlic", "onion"]
    recipe = ["garlic", "onion", "salt", "pepper", "olive oil"]
    matched, missing, coverage = pantry_fit(pantry, recipe)
    assert missing == []
    assert coverage == 1.0
    assert matched == ["garlic", "onion"]


def test_zero_missing_full_pantry_no_staples_needed() -> None:
    pantry = ["pasta", "tomato", "garlic", "basil"]
    recipe = ["pasta", "tomato", "garlic", "basil"]
    matched, missing, coverage = pantry_fit(pantry, recipe)
    assert missing == []
    assert coverage == 1.0
    assert matched == recipe


def test_missing_non_staple_reduces_coverage() -> None:
    pantry = ["garlic"]
    recipe = ["garlic", "onion", "salt"]
    matched, missing, coverage = pantry_fit(pantry, recipe)
    assert matched == ["garlic"]
    assert missing == ["onion"]
    # garlic + salt available (salt staple); onion missing → 2/3
    assert abs(coverage - (2 / 3)) < 1e-12


if __name__ == "__main__":
    test_zero_missing_implies_full_coverage_with_staples()
    test_zero_missing_full_pantry_no_staples_needed()
    test_missing_non_staple_reduces_coverage()
    print("OK pantry_fit coverage tests")
