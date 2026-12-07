"""Tests for dual-system judgment pool export on the sample corpus."""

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
    )
    assert paths["csv"].exists()
    assert paths["meta"].exists()
    assert paths["summary"].exists()

    with paths["csv"].open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert rows
    assert all(row["split"] == "dev" for row in rows)
    # Blinded: no algorithm columns for judges
    assert "retrieved_by" not in rows[0]
    assert "score" not in rows[0]
    assert all(row["relevant"] == "" for row in rows)

    meta = json.loads(paths["meta"].read_text(encoding="utf-8"))
    assert len(meta) == len(rows)
    assert all("retrieved_by" in item for item in meta)

    summary = json.loads(paths["summary"].read_text(encoding="utf-8"))
    assert summary["query_count"] == 3
    assert summary["row_count"] == len(rows)
    # Dedup pool should be <= 20 per query (10+10) and usually less
    for pool in summary["pools"]:
        assert pool["candidate_count"] <= 20
        assert pool["candidate_count"] >= 1


def test_dev_and_test_exports_are_separate(tmp_path: Path) -> None:
    dev = export_judgment_package(
        "dev",
        "data/sample/dev_queries.json",
        output_dir=tmp_path / "dev",
    )
    test = export_judgment_package(
        "test",
        "data/sample/test_queries.json",
        output_dir=tmp_path / "test",
    )
    with dev["csv"].open(newline="", encoding="utf-8") as handle:
        dev_ids = {row["query_id"] for row in csv.DictReader(handle)}
    with test["csv"].open(newline="", encoding="utf-8") as handle:
        test_ids = {row["query_id"] for row in csv.DictReader(handle)}
    assert dev_ids.isdisjoint(test_ids)
    assert all(qid.startswith("dev_") for qid in dev_ids)
    assert all(qid.startswith("test_") for qid in test_ids)


if __name__ == "__main__":
    from pathlib import Path as P

    out = P("evaluation/output/_selftest")
    test_export_dev_split_on_sample(out)
    test_dev_and_test_exports_are_separate(out / "splits")
    print("OK judgment export tests")
