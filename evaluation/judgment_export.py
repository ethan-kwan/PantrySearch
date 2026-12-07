"""
Build blinded human-judgment spreadsheets from dual-system retrieval pools.

Workflow (per query split: ``dev`` or ``test``):
1. Run BM25 and ingredient-aware search with ``top_k`` (default 10).
2. Union / deduplicate recipe IDs for that query.
3. Shuffle candidates with a fixed seed (blind to algorithm).
4. Export a CSV judges can fill (no method / score columns).
5. Write a companion meta JSON (not for judges) recording which system(s)
   retrieved each recipe, for later metric computation.

Does **not** invent relevance labels. Keep ``dev`` and ``test`` exports separate.
"""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path
from typing import Any, Iterable, Literal, Optional, Sequence, Union

from common.interfaces import Recipe, SearchQuery, search
from common.io import (
    DEFAULT_PROCESSED_PATH,
    SAMPLE_RECIPES_PATH,
    load_processed_recipes,
)

PathLike = Union[str, Path]
SplitName = Literal["dev", "test"]

DEFAULT_TOP_K = 10
DEFAULT_SEED = 376


def load_query_file(path: PathLike) -> list[dict[str, Any]]:
    """Load ``data/sample/dev_queries.json`` or ``test_queries.json``."""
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
) -> dict[str, Any]:
    """
    Retrieve top_k from both methods and deduplicate by ``recipe_id``.

    Returns a dict with query fields plus ``candidates`` (deduped recipe ids
    with provenance) before shuffling.
    """
    query_id = str(query_record["query_id"])
    ingredients = list(query_record.get("ingredients") or [])
    query: SearchQuery = {"ingredients": ingredients, "text": None}

    bm25_hits = search(query, method="bm25", top_k=top_k, recipes=list(recipes))
    ia_hits = search(
        query, method="ingredient_aware", top_k=top_k, recipes=list(recipes)
    )

    by_id: dict[str, dict[str, Any]] = {}
    for rank, hit in enumerate(bm25_hits, start=1):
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
        entry["retrieved_by"].append("bm25")
        entry["ranks"]["bm25"] = rank

    for rank, hit in enumerate(ia_hits, start=1):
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
        if "ingredient_aware" not in entry["retrieved_by"]:
            entry["retrieved_by"].append("ingredient_aware")
        entry["ranks"]["ingredient_aware"] = rank

    return {
        "query_id": query_id,
        "ingredients": ingredients,
        "notes": query_record.get("notes"),
        "candidates": list(by_id.values()),
        "bm25_result_count": len(bm25_hits),
        "ingredient_aware_result_count": len(ia_hits),
    }


def build_blind_rows(
    pools: Iterable[dict[str, Any]],
    recipes_by_id: dict[str, Recipe],
    *,
    split: SplitName,
    seed: int = DEFAULT_SEED,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """
    Create blinded judgment rows and analyst meta rows.

    Judgment rows omit algorithm identity. Meta rows keep provenance.
    """
    rng = random.Random(seed)
    judgment_rows: list[dict[str, Any]] = []
    meta_rows: list[dict[str, Any]] = []

    for pool in pools:
        candidates = list(pool["candidates"])
        rng.shuffle(candidates)
        query_ingredients = ", ".join(pool["ingredients"])

        for order, candidate in enumerate(candidates, start=1):
            recipe_id = str(candidate["recipe_id"])
            recipe = recipes_by_id.get(recipe_id, {})
            recipe_ingredients = ", ".join(recipe.get("ingredients") or [])
            judgment_id = f"{split}:{pool['query_id']}:{order:02d}"

            judgment_rows.append(
                {
                    "judgment_id": judgment_id,
                    "split": split,
                    "query_id": pool["query_id"],
                    "query_ingredients": query_ingredients,
                    "display_order": order,
                    "recipe_id": recipe_id,
                    "recipe_name": candidate.get("name") or recipe.get("name", ""),
                    "recipe_ingredients": recipe_ingredients,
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


def write_judgment_csv(rows: Sequence[dict[str, Any]], path: PathLike) -> Path:
    """Write the blinded spreadsheet (CSV; opens in Excel / Sheets)."""
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "judgment_id",
        "split",
        "query_id",
        "query_ingredients",
        "display_order",
        "recipe_id",
        "recipe_name",
        "recipe_ingredients",
        "relevant",
        "judge",
        "notes",
    ]
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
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
) -> dict[str, Path]:
    """
    End-to-end export for one split on a recipe JSONL (sample or processed).

    Example::

        export_judgment_package(
            "dev",
            "data/sample/dev_queries.json",
            recipes_path="data/sample/recipes.jsonl",
        )
    """
    recipes = load_processed_recipes(recipes_path or SAMPLE_RECIPES_PATH)
    recipes_by_id = {str(recipe["recipe_id"]): recipe for recipe in recipes}
    queries = load_query_file(query_path)

    pools = [
        retrieve_pool_for_query(query, recipes, top_k=top_k) for query in queries
    ]
    judgment_rows, meta_rows = build_blind_rows(
        pools, recipes_by_id, split=split, seed=seed
    )

    out_dir = Path(output_dir)
    csv_path = out_dir / f"judgments_{split}_blind.csv"
    meta_path = out_dir / f"judgments_{split}_meta.json"
    summary_path = out_dir / f"judgments_{split}_summary.json"

    write_judgment_csv(judgment_rows, csv_path)
    write_meta_json(meta_rows, meta_path)
    with summary_path.open("w", encoding="utf-8") as handle:
        json.dump(
            {
                "split": split,
                "top_k": top_k,
                "seed": seed,
                "query_count": len(queries),
                "row_count": len(judgment_rows),
                "recipes_path": str(recipes_path or SAMPLE_RECIPES_PATH),
                "query_path": str(query_path),
                "pools": [
                    {
                        "query_id": pool["query_id"],
                        "candidate_count": len(pool["candidates"]),
                        "bm25_result_count": pool["bm25_result_count"],
                        "ingredient_aware_result_count": pool[
                            "ingredient_aware_result_count"
                        ],
                    }
                    for pool in pools
                ],
            },
            handle,
            indent=2,
        )
        handle.write("\n")

    return {
        "csv": csv_path,
        "meta": meta_path,
        "summary": summary_path,
    }


def main() -> None:
    """CLI: export blinded sheets for sample dev and test queries."""
    base = Path("data/sample")
    out = Path("evaluation/output")
    # Prefer Food.com processed corpus when present; sample otherwise.
    recipes_path = (
        DEFAULT_PROCESSED_PATH
        if DEFAULT_PROCESSED_PATH.exists()
        else SAMPLE_RECIPES_PATH
    )
    print(f"Using recipes: {recipes_path}", flush=True)
    for split, filename in (("dev", "dev_queries.json"), ("test", "test_queries.json")):
        paths = export_judgment_package(
            split,  # type: ignore[arg-type]
            base / filename,
            recipes_path=recipes_path,
            output_dir=out,
        )
        print(f"{split}: wrote {paths['csv']} ({paths['summary']})")


if __name__ == "__main__":
    main()
