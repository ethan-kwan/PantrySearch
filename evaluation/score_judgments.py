"""
Join filled human judgments with dual-system export metadata and score methods.

Inputs (from ``judgment_export``):
- ``judgments_{split}_blind.csv`` with judge-filled ``relevant`` (1/0)
- ``judgments_{split}_meta.json`` with ``retrieved_by`` and per-method ranks

Outputs:
- JSON metrics summary (P@5, AP@10, MAP@10, descriptive coverage/missing)
- Comparison charts under ``evaluation/output/``

Does **not** invent relevance labels. Refuses to score when ``relevant`` is empty.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Optional, Sequence, Union

from common.interfaces import SearchQuery, search
from common.io import SAMPLE_RECIPES_PATH, load_processed_recipes
from evaluation.metrics import (
    average_coverage,
    average_missing_ingredients,
    average_precision,
    mean_average_precision,
    precision_at_k,
)

PathLike = Union[str, Path]
RankingName = str  # "bm25" | "ingredient_aware"


def load_judgment_csv(path: PathLike) -> list[dict[str, str]]:
    """Load the (possibly filled) blind judgment CSV."""
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_meta_json(path: PathLike) -> list[dict[str, Any]]:
    """Load analyst-only provenance JSON."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def parse_relevance(value: str) -> Optional[int]:
    """Parse a judge cell into 1/0; blank or invalid → None."""
    text = (value or "").strip().lower()
    if text in {"1", "true", "yes", "y", "relevant"}:
        return 1
    if text in {"0", "false", "no", "n", "irrelevant"}:
        return 0
    return None


def build_label_map(rows: Sequence[dict[str, str]]) -> dict[tuple[str, str], int]:
    """
    Map (query_id, recipe_id) → binary relevance.

    Raises ValueError if any row is still unlabeled.
    """
    labels: dict[tuple[str, str], int] = {}
    missing: list[str] = []
    for row in rows:
        key = (str(row["query_id"]), str(row["recipe_id"]))
        parsed = parse_relevance(row.get("relevant", ""))
        if parsed is None:
            missing.append(str(row.get("judgment_id", key)))
            continue
        labels[key] = parsed
    if missing:
        preview = ", ".join(missing[:5])
        more = f" (+{len(missing) - 5} more)" if len(missing) > 5 else ""
        raise ValueError(
            "Cannot score: unlabeled judgments remain "
            f"({len(missing)} rows). Fill the relevant column first. "
            f"Examples: {preview}{more}"
        )
    return labels


def pooled_relevant_counts(
    labels: dict[tuple[str, str], int],
) -> dict[str, int]:
    """Per-query pooled R: unique recipes labeled relevant for that query."""
    counts: dict[str, int] = defaultdict(int)
    for (query_id, _recipe_id), value in labels.items():
        if value == 1:
            counts[query_id] += 1
    return dict(counts)


def ranked_relevances_for_method(
    meta_rows: Sequence[dict[str, Any]],
    labels: dict[tuple[str, str], int],
    method: RankingName,
    *,
    top_k: int = 10,
) -> dict[str, list[int]]:
    """
    Rebuild each query's ranked binary list for one method from meta ranks.

    Recipes not retrieved by ``method`` are omitted. Gaps (rank holes) are not
    inserted; we sort by the recorded rank and truncate at ``top_k``.
    """
    by_query: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for row in meta_rows:
        ranks = row.get("ranks") or {}
        if method not in ranks:
            continue
        query_id = str(row["query_id"])
        recipe_id = str(row["recipe_id"])
        rank = int(ranks[method])
        by_query[query_id].append((rank, recipe_id))

    relevances: dict[str, list[int]] = {}
    for query_id, pairs in by_query.items():
        pairs.sort(key=lambda item: item[0])
        ranked_ids = [recipe_id for _rank, recipe_id in pairs[:top_k]]
        relevances[query_id] = [
            labels.get((query_id, recipe_id), 0) for recipe_id in ranked_ids
        ]
    return relevances


def score_methods(
    labels: dict[tuple[str, str], int],
    meta_rows: Sequence[dict[str, Any]],
    *,
    precision_k: int = 5,
    map_k: int = 10,
    methods: Sequence[RankingName] = ("bm25", "ingredient_aware"),
) -> dict[str, Any]:
    """Compute P@k / AP@k / MAP@k per method using pooled R."""
    pooled_r = pooled_relevant_counts(labels)
    query_ids = sorted({qid for qid, _rid in labels})
    report: dict[str, Any] = {
        "query_ids": query_ids,
        "pooled_relevant": pooled_r,
        "methods": {},
    }

    for method in methods:
        ranked = ranked_relevances_for_method(
            meta_rows, labels, method, top_k=map_k
        )
        # Align lists to query_ids; missing retrieval → empty list (P@k=0)
        relevances_list = [ranked.get(qid, []) for qid in query_ids]
        r_list = [pooled_r.get(qid, 0) for qid in query_ids]

        per_query = []
        for qid, rels, r_count in zip(query_ids, relevances_list, r_list):
            per_query.append(
                {
                    "query_id": qid,
                    "precision_at_k": precision_at_k(rels, k=precision_k),
                    "average_precision": average_precision(
                        rels, k=map_k, num_relevant=r_count
                    ),
                    "retrieved": len(rels),
                    "pooled_relevant": r_count,
                }
            )

        report["methods"][method] = {
            f"precision_at_{precision_k}": sum(
                item["precision_at_k"] for item in per_query
            )
            / max(len(per_query), 1),
            f"map_at_{map_k}": mean_average_precision(
                relevances_list, k=map_k, num_relevant_per_query=r_list
            ),
            "per_query": per_query,
        }
    return report


def descriptive_pantry_metrics(
    query_records: Sequence[dict[str, Any]],
    recipes: list[Any],
    *,
    methods: Sequence[RankingName] = ("bm25", "ingredient_aware"),
    top_k: int = 10,
) -> dict[str, Any]:
    """
    Secondary descriptive stats from live retrieval (not human relevance).

    Useful after Food.com is wired; optional for sample scoring.
    """
    out: dict[str, Any] = {}
    for method in methods:
        coverages: list[float] = []
        missings: list[float] = []
        for record in query_records:
            query: SearchQuery = {
                "ingredients": list(record.get("ingredients") or []),
                "text": None,
            }
            hits = search(
                query, method=method, top_k=top_k, recipes=recipes  # type: ignore[arg-type]
            )
            coverages.append(average_coverage(hits))
            missings.append(average_missing_ingredients(hits))
        out[method] = {
            "average_coverage": sum(coverages) / max(len(coverages), 1),
            "average_missing_ingredients": sum(missings) / max(len(missings), 1),
            "query_count": len(query_records),
        }
    return out


def write_comparison_charts(report: dict[str, Any], output_dir: PathLike) -> dict[str, Path]:
    """Save simple matplotlib comparison bars for P@5 and MAP@10."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    methods = list(report.get("methods", {}))
    if not methods:
        return {}

    p5 = [report["methods"][m].get("precision_at_5", 0.0) for m in methods]
    maps = [report["methods"][m].get("map_at_10", 0.0) for m in methods]
    labels = [
        "BM25" if m == "bm25" else "Ingredient-aware" for m in methods
    ]

    paths: dict[str, Path] = {}

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(labels, p5, color=["#32664f", "#b85d43"][: len(labels)])
    ax.set_ylim(0, 1)
    ax.set_ylabel("Precision@5")
    ax.set_title("Precision@5 by ranking method")
    fig.tight_layout()
    p5_path = out_dir / "comparison_precision_at_5.png"
    fig.savefig(p5_path, dpi=140)
    plt.close(fig)
    paths["precision_at_5"] = p5_path

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(labels, maps, color=["#32664f", "#b85d43"][: len(labels)])
    ax.set_ylim(0, 1)
    ax.set_ylabel("MAP@10")
    ax.set_title("MAP@10 by ranking method")
    fig.tight_layout()
    map_path = out_dir / "comparison_map_at_10.png"
    fig.savefig(map_path, dpi=140)
    plt.close(fig)
    paths["map_at_10"] = map_path

    return paths


def score_judgment_package(
    split: str,
    *,
    judgment_csv: PathLike,
    meta_json: PathLike,
    output_dir: PathLike = Path("evaluation/output"),
    query_path: Optional[PathLike] = None,
    recipes_path: Optional[PathLike] = None,
    include_descriptive: bool = False,
) -> dict[str, Any]:
    """
    End-to-end scoring for one split after humans fill the blind CSV.
    """
    rows = load_judgment_csv(judgment_csv)
    meta = load_meta_json(meta_json)
    labels = build_label_map(rows)
    report = score_methods(labels, meta)
    report["split"] = split
    report["judgment_csv"] = str(judgment_csv)
    report["meta_json"] = str(meta_json)

    if include_descriptive and query_path is not None:
        queries = json.loads(Path(query_path).read_text(encoding="utf-8"))
        recipes = load_processed_recipes(recipes_path or SAMPLE_RECIPES_PATH)
        report["descriptive"] = descriptive_pantry_metrics(queries, recipes)

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_path = out_dir / f"scores_{split}.json"
    summary_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    chart_paths = write_comparison_charts(report, out_dir / f"charts_{split}")
    report["summary_path"] = str(summary_path)
    report["chart_paths"] = {key: str(path) for key, path in chart_paths.items()}
    return report


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Score filled dual-system judgment sheets (no label invention)."
    )
    parser.add_argument("--split", choices=["dev", "test"], required=True)
    parser.add_argument(
        "--judgment-csv",
        type=Path,
        help="Filled blind CSV (default: evaluation/output/judgments_{split}_blind.csv)",
    )
    parser.add_argument(
        "--meta-json",
        type=Path,
        help="Export meta JSON (default: evaluation/output/judgments_{split}_meta.json)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("evaluation/output"),
    )
    parser.add_argument(
        "--include-descriptive",
        action="store_true",
        help="Also compute avg coverage/missing via live retrieval",
    )
    parser.add_argument("--query-path", type=Path, default=None)
    parser.add_argument("--recipes-path", type=Path, default=None)
    args = parser.parse_args()

    split = args.split
    judgment_csv = args.judgment_csv or Path(
        f"evaluation/output/judgments_{split}_blind.csv"
    )
    meta_json = args.meta_json or Path(
        f"evaluation/output/judgments_{split}_meta.json"
    )
    report = score_judgment_package(
        split,
        judgment_csv=judgment_csv,
        meta_json=meta_json,
        output_dir=args.output_dir,
        query_path=args.query_path,
        recipes_path=args.recipes_path,
        include_descriptive=args.include_descriptive,
    )
    print(json.dumps({
        "split": report["split"],
        "methods": {
            name: {
                k: v
                for k, v in payload.items()
                if k != "per_query"
            }
            for name, payload in report["methods"].items()
        },
        "summary_path": report["summary_path"],
        "chart_paths": report["chart_paths"],
    }, indent=2))


if __name__ == "__main__":
    main()
