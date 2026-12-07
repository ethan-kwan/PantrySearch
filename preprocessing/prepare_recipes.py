"""Load Food.com recipes and export the shared Recipe JSONL format."""
from __future__ import annotations

import ast
import csv
import json
from pathlib import Path
from typing import Optional

from common.interfaces import Recipe
from common.normalization import normalize_ingredient as shared_normalize_ingredient
from common.normalization import normalize_ingredients

RAW_DIR = Path("data/raw")
PROCESSED_PATH = Path("data/processed/recipes.jsonl")


def load_raw_recipes(raw_path: Optional[Path] = None) -> list[Recipe]:
    path = Path(raw_path) if raw_path is not None else RAW_DIR / "RAW_recipes.csv"
    recipes = []
    seen_ids = set()
    skipped = 0
    print("Reading", path, flush=True)
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required = {"id", "name", "ingredients", "steps", "minutes", "tags"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("RAW_recipes.csv is missing required columns")
        for i, row in enumerate(reader, 1):
            try:
                ingredients = normalize_ingredients(ast.literal_eval(row["ingredients"]))
                ingredients = list(dict.fromkeys(ingredients))
                steps = ast.literal_eval(row["steps"])
                tags = ast.literal_eval(row["tags"])
                instructions = "\n".join(
                    f"{i + 1}. {step.strip()}" for i, step in enumerate(steps)
                )
                name = " ".join(row["name"].split()).title()
                recipe_id = row["id"].strip()
                try:
                    minutes = int(row["minutes"])
                    if minutes < 0:
                        minutes = None
                except (ValueError, TypeError):
                    minutes = None
                if not recipe_id or not name or not ingredients or not instructions or recipe_id in seen_ids:
                    skipped += 1
                else:
                    recipes.append(Recipe(recipe_id=recipe_id, name=name, ingredients=ingredients,
                                          instructions=instructions, minutes=minutes, tags=tags))
                    seen_ids.add(recipe_id)
            except (ValueError, SyntaxError, TypeError, AttributeError):
                skipped += 1
            if i % 10000 == 0:
                print(f"{i:,} rows read", flush=True)
    print(f"Loaded {len(recipes):,} recipes; skipped {skipped:,} rows", flush=True)
    return recipes


def normalize_ingredient(ingredient: str) -> str:
    return shared_normalize_ingredient(ingredient)


def prepare_recipes(raw_path: Optional[Path] = None,
                    output_path: Optional[Path] = None) -> list[Recipe]:
    recipes = load_raw_recipes(raw_path)
    path = Path(output_path) if output_path is not None else PROCESSED_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    print("Writing", path, flush=True)
    with path.open("w", encoding="utf-8", newline="\n") as file:
        for recipe in recipes:
            file.write(json.dumps(recipe, ensure_ascii=False) + "\n")
    print(f"Saved {len(recipes):,} recipes to {path}", flush=True)
    return recipes


if __name__ == "__main__":
    prepare_recipes()
