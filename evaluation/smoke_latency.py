"""
Smoke-test BM25 and ingredient-aware ranking on a recipe corpus.

Reports load / index / query latency. Does not invent judgments.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from common.interfaces import SearchQuery
from common.io import DEFAULT_PROCESSED_PATH, SAMPLE_RECIPES_PATH, load_processed_recipes
from ranking.bm25_ranker import build_bm25_index, rank_bm25
from ranking.ingredient_ranker import rank_ingredient_aware

DEFAULT_QUERIES = [
    ["chicken", "rice", "garlic"],
    ["pasta", "tomato", "garlic"],
    ["egg", "spinach", "cheese"],
    ["salmon", "rice", "garlic"],
    ["chickpeas", "cucumber", "tomato"],
]


def run_smoke(
    recipes_path: Path,
    *,
    top_k: int = 10,
    queries: list[list[str]] | None = None,
) -> dict:
    queries = queries or DEFAULT_QUERIES
    t0 = time.perf_counter()
    recipes = load_processed_recipes(recipes_path)
    load_sec = time.perf_counter() - t0

    t1 = time.perf_counter()
    index = build_bm25_index(recipes)
    index_sec = time.perf_counter() - t1

    bm25_times: list[float] = []
    ia_times: list[float] = []
    samples: list[dict] = []

    for pantry in queries:
        query: SearchQuery = {"ingredients": pantry, "text": None}

        t = time.perf_counter()
        bm25_hits = rank_bm25(query, recipes, top_k=top_k, index=index)
        bm25_times.append(time.perf_counter() - t)

        t = time.perf_counter()
        ia_hits = rank_ingredient_aware(query, recipes, top_k=top_k)
        ia_times.append(time.perf_counter() - t)

        samples.append(
            {
                "pantry": pantry,
                "bm25_top": [
                    {
                        "recipe_id": hit["recipe_id"],
                        "name": hit["name"],
                        "score": round(hit["score"], 4),
                        "coverage": round(hit["coverage"], 4),
                        "missing": len(hit["missing_ingredients"]),
                    }
                    for hit in bm25_hits[:3]
                ],
                "ingredient_aware_top": [
                    {
                        "recipe_id": hit["recipe_id"],
                        "name": hit["name"],
                        "score": round(hit["score"], 4),
                        "coverage": round(hit["coverage"], 4),
                        "missing": len(hit["missing_ingredients"]),
                    }
                    for hit in ia_hits[:3]
                ],
            }
        )

    return {
        "recipes_path": str(recipes_path),
        "recipe_count": len(recipes),
        "load_sec": round(load_sec, 3),
        "bm25_index_sec": round(index_sec, 3),
        "bm25_query_sec_mean": round(sum(bm25_times) / len(bm25_times), 3),
        "bm25_query_sec": [round(x, 3) for x in bm25_times],
        "ingredient_aware_query_sec_mean": round(sum(ia_times) / len(ia_times), 3),
        "ingredient_aware_query_sec": [round(x, 3) for x in ia_times],
        "samples": samples,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--recipes-path",
        type=Path,
        default=None,
        help="JSONL path (default: processed if present, else sample)",
    )
    parser.add_argument("--top-k", type=int, default=10)
    args = parser.parse_args()

    path = args.recipes_path
    if path is None:
        path = (
            DEFAULT_PROCESSED_PATH
            if DEFAULT_PROCESSED_PATH.exists()
            else SAMPLE_RECIPES_PATH
        )

    report = run_smoke(path, top_k=args.top_k)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
