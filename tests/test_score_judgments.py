"""Unit tests for judgment scoring using a tiny synthetic fixture (not final eval)."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from evaluation.score_judgments import (
    build_label_map,
    score_judgment_package,
    score_methods,
)


def _write_fixture(tmp_path: Path) -> tuple[Path, Path]:
    """Hand-built labels: not used for reported Food.com evaluation."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    csv_path = tmp_path / "judgments_dev_blind.csv"
    meta_path = tmp_path / "judgments_dev_meta.json"

    rows = [
        {
            "judgment_id": "dev:q1:01",
            "split": "dev",
            "query_id": "q1",
            "query_ingredients": "a, b",
            "display_order": "1",
            "recipe_id": "r1",
            "recipe_name": "R1",
            "recipe_ingredients": "a",
            "relevant": "1",
            "judge": "test",
            "notes": "",
        },
        {
            "judgment_id": "dev:q1:02",
            "split": "dev",
            "query_id": "q1",
            "query_ingredients": "a, b",
            "display_order": "2",
            "recipe_id": "r2",
            "recipe_name": "R2",
            "recipe_ingredients": "x",
            "relevant": "0",
            "judge": "test",
            "notes": "",
        },
        {
            "judgment_id": "dev:q1:03",
            "split": "dev",
            "query_id": "q1",
            "query_ingredients": "a, b",
            "display_order": "3",
            "recipe_id": "r3",
            "recipe_name": "R3",
            "recipe_ingredients": "b",
            "relevant": "1",
            "judge": "test",
            "notes": "",
        },
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    meta = [
        {
            "judgment_id": "dev:q1:01",
            "split": "dev",
            "query_id": "q1",
            "recipe_id": "r1",
            "retrieved_by": ["bm25", "ingredient_aware"],
            "ranks": {"bm25": 1, "ingredient_aware": 2},
        },
        {
            "judgment_id": "dev:q1:02",
            "split": "dev",
            "query_id": "q1",
            "recipe_id": "r2",
            "retrieved_by": ["bm25"],
            "ranks": {"bm25": 2},
        },
        {
            "judgment_id": "dev:q1:03",
            "split": "dev",
            "query_id": "q1",
            "recipe_id": "r3",
            "retrieved_by": ["ingredient_aware", "bm25"],
            "ranks": {"ingredient_aware": 1, "bm25": 3},
        },
    ]
    meta_path.write_text(json.dumps(meta), encoding="utf-8")
    return csv_path, meta_path


def test_refuses_unlabeled_rows(tmp_path: Path) -> None:
    csv_path, _meta = _write_fixture(tmp_path)
    # Blank one label
    text = csv_path.read_text(encoding="utf-8").replace(",1,test,", ",,test,", 1)
    csv_path.write_text(text, encoding="utf-8")
    rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
    try:
        build_label_map(rows)
        raise AssertionError("expected ValueError for unlabeled rows")
    except ValueError as exc:
        assert "unlabeled" in str(exc)


def test_score_methods_manual_example(tmp_path: Path) -> None:
    csv_path, meta_path = _write_fixture(tmp_path)
    rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
    labels = build_label_map(rows)
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    report = score_methods(labels, meta)

    # BM25 ranks: r1(rel), r2(nrel), r3(rel)
    # P@5 = 2/5 = 0.4; AP with R=2: (1/1 + 2/3) / 2
    bm25 = report["methods"]["bm25"]["per_query"][0]
    assert abs(bm25["precision_at_k"] - 0.4) < 1e-12
    assert abs(bm25["average_precision"] - (1.0 + 2 / 3) / 2) < 1e-12

    # IA ranks: r3(rel), r1(rel) → P@5=2/5; AP=(1 + 1)/2 = 1.0
    ia = report["methods"]["ingredient_aware"]["per_query"][0]
    assert abs(ia["precision_at_k"] - 0.4) < 1e-12
    assert abs(ia["average_precision"] - 1.0) < 1e-12


def test_score_package_writes_charts(tmp_path: Path) -> None:
    csv_path, meta_path = _write_fixture(tmp_path)
    report = score_judgment_package(
        "dev",
        judgment_csv=csv_path,
        meta_json=meta_path,
        output_dir=tmp_path / "out",
    )
    assert Path(report["summary_path"]).exists()
    assert Path(report["chart_paths"]["precision_at_5"]).exists()
    assert Path(report["chart_paths"]["map_at_10"]).exists()


if __name__ == "__main__":
    out = Path("evaluation/output/_score_selftest")
    out.mkdir(parents=True, exist_ok=True)
    test_refuses_unlabeled_rows(out / "unlabeled")
    test_score_methods_manual_example(out)
    (out / "pkg").mkdir(parents=True, exist_ok=True)
    test_score_package_writes_charts(out / "pkg")
    print("OK score_judgments tests")
