"""Tests for multi-system judgment pool export on the sample corpus."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from evaluation.judgment_export import export_judgment_package


def test_export_dev_split_on_sample(tmp_path: Path) -> None:
    paths = export_judgment_package(
        "dev",
        Path("data/sample/dev_queries.json"),
        recipes_path=Path("data/sample/recipes.jsonl"),
        output_dir=tmp_path,
        top_k=10,
        seed=376,
        ia_weight_candidates=((1.0, 0.15), (1.0, 0.30)),
    )
    assert paths["csv"].exists()
    assert paths["meta"].exists()
    assert paths["summary"].exists()

    with paths["csv"].open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert rows
    assert all(row["split"] == "dev" for row in rows)
    # Blinded: no algorithm / weight columns for judges
    assert "retrieved_by" not in rows[0]
    assert "score" not in rows[0]
    assert "recipe_ingredients" in rows[0]
    assert "instructions_preview" in rows[0]
    assert all(row["relevant"] == "" for row in rows)

    meta = json.loads(paths["meta"].read_text(encoding="utf-8"))
    assert len(meta) == len(rows)
    assert all("retrieved_by" in item for item in meta)

    summary = json.loads(paths["summary"].read_text(encoding="utf-8"))
    assert summary["query_count"] == 3
    assert summary["row_count"] == len(rows)
    # BM25 + 2 IA settings → at most 30 candidates per query before corpus limits
    for pool in summary["pools"]:
        assert pool["candidate_count"] <= 30
        assert pool["candidate_count"] >= 1


def test_refuses_test_export_until_allowed(tmp_path: Path) -> None:
    try:
        export_judgment_package(
            "test",
            "data/sample/test_queries.json",
            recipes_path="data/sample/recipes.jsonl",
            output_dir=tmp_path,
            ia_weight_candidates=((1.0, 0.15),),
        )
        raise AssertionError("expected RuntimeError blocking test export")
    except RuntimeError as exc:
        assert "Refusing to export held-out test" in str(exc)


def test_dev_and_test_exports_are_separate_when_allowed(tmp_path: Path) -> None:
    dev = export_judgment_package(
        "dev",
        "data/sample/dev_queries.json",
        recipes_path="data/sample/recipes.jsonl",
        output_dir=tmp_path / "dev",
        ia_weight_candidates=((1.0, 0.15),),
    )
    test = export_judgment_package(
        "test",
        "data/sample/test_queries.json",
        recipes_path="data/sample/recipes.jsonl",
        output_dir=tmp_path / "test",
        ia_weight_candidates=((1.0, 0.15),),
        allow_test_export=True,
    )
    with dev["csv"].open(newline="", encoding="utf-8") as handle:
        dev_ids = {row["query_id"] for row in csv.DictReader(handle)}
    with test["csv"].open(newline="", encoding="utf-8") as handle:
        test_ids = {row["query_id"] for row in csv.DictReader(handle)}
    assert dev_ids.isdisjoint(test_ids)
    assert all(qid.startswith("dev_") for qid in dev_ids)
    assert all(qid.startswith("test_") for qid in test_ids)


if __name__ == "__main__":
    out = Path("evaluation/output/_selftest")
    test_export_dev_split_on_sample(out)
    test_refuses_test_export_until_allowed(out / "blocked")
    test_dev_and_test_exports_are_separate_when_allowed(out / "splits")
    print("OK judgment export tests")
