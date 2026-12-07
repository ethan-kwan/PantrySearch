"""
Build blinded human-judgment spreadsheets from multi-system retrieval pools.

Workflow (typically **dev** first):
1. Run BM25 and one or more ingredient-aware weight settings (top_k each).
2. Union / deduplicate recipe IDs for that query.
3. Shuffle candidates with a fixed seed (blind to algorithm / weights).
4. Export a CSV judges can fill (no method / score / weight columns).
5. Write analyst-only meta JSON with provenance for later scoring.

Does **not** invent relevance labels.
Do **not** export held-out **test** rankings until IA weights are finalized on dev.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path
from typing import Any, Iterable, Literal, Optional, Sequence, Union

from common.interfaces import Recipe, SearchQuery
from common.io import (
    DEFAULT_PROCESSED_PATH,
    SAMPLE_RECIPES_PATH,
    load_processed_recipes,
)
from ranking.bm25_ranker import BM25RecipeIndex, build_bm25_index, rank_bm25
from ranking.ingredient_ranker import rank_ingredient_aware

PathLike = Union[str, Path]
SplitName = Literal["dev", "test"]

DEFAULT_TOP_K = 10
DEFAULT_SEED = 376

# Small candidate set for **dev** pooling / weight selection (D21 / D30).
# Do not tune these on held-out test queries.
DEFAULT_IA_WEIGHT_CANDIDATES: tuple[tuple[float, float], ...] = (
    (1.0, 0.05),
    (1.0, 0.15),
    (1.0, 0.30),
    (1.0, 0.50),
)


def ia_system_key(coverage_weight: float, missing_penalty: float) -> str:
    """Stable method id for meta ranks, e.g. ``ia_cw1.0_mp0.15``."""
    return f"ia_cw{coverage_weight:g}_mp{missing_penalty:g}"


def load_query_file(path: PathLike) -> list[dict[str, Any]]:
    """Load a JSON list of query records."""
    query_path = Path(path)
    with query_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    if not isinstance(payload, list):
        raise ValueError(f"Query file must be a JSON list: {query_path}")
    return payload


def retrieve_pool_for_query(
    query_record: dict[str, Any],
    recipes: Sequence[Recipe],
    *,
    top_k: int = DEFAULT_TOP_K,
    bm25_index: Optional[BM25RecipeIndex] = None,
    ia_weight_candidates: Sequence[tuple[float, float]] = DEFAULT_IA_WEIGHT_CANDIDATES,
) -> dict[str, Any]:
    """
    Retrieve top_k from BM25 and each IA weight setting; dedupe by ``recipe_id``.
    """
    query_id = str(query_record["query_id"])
    ingredients = list(query_record.get("ingredients") or [])
    query: SearchQuery = {"ingredients": ingredients, "text": None}
    recipe_list = list(recipes)

    by_id: dict[str, dict[str, Any]] = {}
    system_counts: dict[str, int] = {}

    def _add_hits(system: str, hits: Sequence[dict[str, Any]]) -> None:
        system_counts[system] = len(hits)
        for rank, hit in enumerate(hits, start=1):
            recipe_id = str(hit["recipe_id"])
            entry = by_id.setdefault(
                recipe_id,
                {
                    "recipe_id": recipe_id,
                    "name": hit["name"],
                    "retrieved_by": [],
                    "ranks": {},
                },
            )
            if system not in entry["retrieved_by"]:
                entry["retrieved_by"].append(system)
            entry["ranks"][system] = rank

    bm25_hits = rank_bm25(
        query, recipe_list, top_k=top_k, index=bm25_index
    )
    _add_hits("bm25", bm25_hits)

    for coverage_weight, missing_penalty in ia_weight_candidates:
        key = ia_system_key(coverage_weight, missing_penalty)
        ia_hits = rank_ingredient_aware(
            query,
            recipe_list,
            top_k=top_k,
            coverage_weight=coverage_weight,
            missing_penalty=missing_penalty,
        )
        _add_hits(key, ia_hits)

    return {
        "query_id": query_id,
        "ingredients": ingredients,
        "scenario": query_record.get("scenario"),
        "pantry_size": query_record.get("pantry_size"),
        "notes": query_record.get("notes"),
        "candidates": list(by_id.values()),
        "system_counts": system_counts,
    }


def _instruction_preview(instructions: str, max_chars: int = 280) -> str:
    text = " ".join((instructions or "").split())
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 1].rstrip() + "…"


def _tag_preview(tags: Sequence[str], max_tags: int = 8) -> str:
    return ", ".join(list(tags)[:max_tags])


def build_blind_rows(
    pools: Iterable[dict[str, Any]],
    recipes_by_id: dict[str, Recipe],
    *,
    split: SplitName,
    seed: int = DEFAULT_SEED,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """
    Create blinded judgment rows and analyst meta rows.

    Judgment rows omit algorithm / weight identity. Meta rows keep provenance.
    """
    rng = random.Random(seed)
    judgment_rows: list[dict[str, Any]] = []
    meta_rows: list[dict[str, Any]] = []

    for pool in pools:
        candidates = list(pool["candidates"])
        rng.shuffle(candidates)
        query_ingredients = ", ".join(pool["ingredients"])
        scenario = pool.get("scenario") or ""

        for order, candidate in enumerate(candidates, start=1):
            recipe_id = str(candidate["recipe_id"])
            recipe = recipes_by_id.get(recipe_id, {})
            recipe_ingredients = ", ".join(recipe.get("ingredients") or [])
            minutes = recipe.get("minutes")
            minutes_str = "" if minutes is None else str(minutes)
            tags = _tag_preview(list(recipe.get("tags") or []))
            preview = _instruction_preview(str(recipe.get("instructions") or ""))
            judgment_id = f"{split}:{pool['query_id']}:{order:03d}"

            judgment_rows.append(
                {
                    "judgment_id": judgment_id,
                    "split": split,
                    "query_id": pool["query_id"],
                    "scenario": scenario,
                    "query_ingredients": query_ingredients,
                    "display_order": order,
                    "recipe_id": recipe_id,
                    "recipe_name": candidate.get("name") or recipe.get("name", ""),
                    "minutes": minutes_str,
                    "tags": tags,
                    "recipe_ingredients": recipe_ingredients,
                    "instructions_preview": preview,
                    "relevant": "",  # judge fills 1 / 0
                    "judge": "",
                    "notes": "",
                }
            )
            meta_rows.append(
                {
                    "judgment_id": judgment_id,
                    "split": split,
                    "query_id": pool["query_id"],
                    "recipe_id": recipe_id,
                    "retrieved_by": candidate.get("retrieved_by", []),
                    "ranks": candidate.get("ranks", {}),
                }
            )

    return judgment_rows, meta_rows


JUDGMENT_FIELDNAMES = [
    "judgment_id",
    "split",
    "query_id",
    "scenario",
    "query_ingredients",
    "display_order",
    "recipe_id",
    "recipe_name",
    "minutes",
    "tags",
    "recipe_ingredients",
    "instructions_preview",
    "relevant",
    "judge",
    "notes",
]


def write_judgment_csv(rows: Sequence[dict[str, Any]], path: PathLike) -> Path:
    """Write the blinded spreadsheet (CSV; opens in Excel / Sheets)."""
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=JUDGMENT_FIELDNAMES)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in JUDGMENT_FIELDNAMES})
    return output


def write_meta_json(rows: Sequence[dict[str, Any]], path: PathLike) -> Path:
    """Write analyst-only provenance (do not share with judges)."""
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        json.dump(list(rows), handle, indent=2)
        handle.write("\n")
    return output


def export_judgment_package(
    split: SplitName,
    query_path: PathLike,
    *,
    recipes_path: Optional[PathLike] = None,
    output_dir: PathLike = Path("evaluation/output"),
    top_k: int = DEFAULT_TOP_K,
    seed: int = DEFAULT_SEED,
    ia_weight_candidates: Sequence[tuple[float, float]] = DEFAULT_IA_WEIGHT_CANDIDATES,
    allow_test_export: bool = False,
) -> dict[str, Path]:
    """
    End-to-end export for one split on a recipe JSONL.

    Held-out ``test`` export is blocked unless ``allow_test_export=True``
    (only after IA weights are finalized on dev).
    """
    if split == "test" and not allow_test_export:
        raise RuntimeError(
            "Refusing to export held-out test rankings until ingredient-aware "
            "weights are finalized on dev. Pass allow_test_export=True only then."
        )

    resolved_recipes = Path(recipes_path) if recipes_path else (
        DEFAULT_PROCESSED_PATH
        if DEFAULT_PROCESSED_PATH.exists()
        else SAMPLE_RECIPES_PATH
    )
    print(f"Loading recipes from {resolved_recipes} …", flush=True)
    recipes = load_processed_recipes(resolved_recipes)
    recipes_by_id = {str(recipe["recipe_id"]): recipe for recipe in recipes}
    queries = load_query_file(query_path)

    print("Building BM25 index …", flush=True)
    bm25_index = build_bm25_index(recipes)

    pools: list[dict[str, Any]] = []
    for index, query in enumerate(queries, start=1):
        print(
            f"[{index}/{len(queries)}] pooling {query.get('query_id')} …",
            flush=True,
        )
        pools.append(
            retrieve_pool_for_query(
                query,
                recipes,
                top_k=top_k,
                bm25_index=bm25_index,
                ia_weight_candidates=ia_weight_candidates,
            )
        )

    judgment_rows, meta_rows = build_blind_rows(
        pools, recipes_by_id, split=split, seed=seed
    )

    out_dir = Path(output_dir)
    csv_path = out_dir / f"judgments_{split}_blind.csv"
    meta_path = out_dir / f"judgments_{split}_meta.json"
    summary_path = out_dir / f"judgments_{split}_summary.json"

    write_judgment_csv(judgment_rows, csv_path)
    write_meta_json(meta_rows, meta_path)

    pool_sizes = [len(pool["candidates"]) for pool in pools]
    summary = {
        "split": split,
        "top_k": top_k,
        "seed": seed,
        "query_count": len(queries),
        "row_count": len(judgment_rows),
        "mean_pool_size": round(sum(pool_sizes) / max(len(pool_sizes), 1), 2),
        "max_pool_size": max(pool_sizes) if pool_sizes else 0,
        "min_pool_size": min(pool_sizes) if pool_sizes else 0,
        "estimated_judgments": len(judgment_rows),
        "recipes_path": str(resolved_recipes),
        "query_path": str(query_path),
        "ia_weight_candidates": [
            {"coverage_weight": cw, "missing_penalty": mp, "key": ia_system_key(cw, mp)}
            for cw, mp in ia_weight_candidates
        ],
        "systems": ["bm25"]
        + [ia_system_key(cw, mp) for cw, mp in ia_weight_candidates],
        "pools": [
            {
                "query_id": pool["query_id"],
                "scenario": pool.get("scenario"),
                "candidate_count": len(pool["candidates"]),
                "system_counts": pool.get("system_counts", {}),
            }
            for pool in pools
        ],
    }
    with summary_path.open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
        handle.write("\n")

    print(
        f"Wrote {len(judgment_rows)} blind rows → {csv_path}",
        flush=True,
    )
    return {
        "csv": csv_path,
        "meta": meta_path,
        "summary": summary_path,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Export blinded judgment CSV (dev by default; blocks test)."
    )
    parser.add_argument(
        "--split",
        choices=["dev", "test"],
        default="dev",
        help="Only export test after weights are finalized (--allow-test-export).",
    )
    parser.add_argument(
        "--query-path",
        type=Path,
        default=None,
        help="Defaults to evaluation/queries/{split}_queries.json",
    )
    parser.add_argument("--recipes-path", type=Path, default=None)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("evaluation/output"),
    )
    parser.add_argument("--top-k", type=int, default=DEFAULT_TOP_K)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument(
        "--allow-test-export",
        action="store_true",
        help="Required to export held-out test rankings after weight finalization.",
    )
    parser.add_argument(
        "--default-ia-only",
        action="store_true",
        help="Pool BM25 + single default IA (1.0 / 0.15) only (legacy dual pool).",
    )
    args = parser.parse_args()

    split: SplitName = args.split  # type: ignore[assignment]
    query_path = args.query_path or Path(f"evaluation/queries/{split}_queries.json")
    ia_weights: Sequence[tuple[float, float]]
    if args.default_ia_only:
        ia_weights = ((1.0, 0.15),)
    else:
        ia_weights = DEFAULT_IA_WEIGHT_CANDIDATES

    export_judgment_package(
        split,
        query_path,
        recipes_path=args.recipes_path,
        output_dir=args.output_dir,
        top_k=args.top_k,
        seed=args.seed,
        ia_weight_candidates=ia_weights,
        allow_test_export=args.allow_test_export,
    )


if __name__ == "__main__":
    main()
