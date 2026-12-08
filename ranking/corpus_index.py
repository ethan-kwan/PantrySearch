"""
Inverted index over recipe ingredients for fast candidate retrieval.

Does **not** change ranking formulas. It only skips recipes with zero pantry
overlap instead of scanning the full corpus on every query.
"""

from __future__ import annotations

from dataclasses import dataclass

from common.interfaces import Recipe
from common.pantry_fit import normalized_unique_ingredients


@dataclass
class RecipeCorpusIndex:
    """Precomputed ingredient sets + postings aligned with ``recipes``."""

    recipes: list[Recipe]
    recipe_ids: list[str]
    recipe_names: list[str]
    ingredient_lists: list[list[str]]
    ingredient_sets: list[frozenset[str]]
    postings: dict[str, list[int]]


def build_corpus_index(recipes: list[Recipe]) -> RecipeCorpusIndex:
    """Normalize ingredients once and build ingredient → recipe-index postings."""
    recipe_ids: list[str] = []
    recipe_names: list[str] = []
    ingredient_lists: list[list[str]] = []
    ingredient_sets: list[frozenset[str]] = []
    postings: dict[str, list[int]] = {}

    for index, recipe in enumerate(recipes):
        recipe_ids.append(str(recipe.get("recipe_id", "")))
        recipe_names.append(str(recipe.get("name", "")))
        terms = normalized_unique_ingredients(list(recipe.get("ingredients", [])))
        ingredient_lists.append(terms)
        term_set = frozenset(terms)
        ingredient_sets.append(term_set)
        for term in term_set:
            postings.setdefault(term, []).append(index)

    return RecipeCorpusIndex(
        recipes=recipes,
        recipe_ids=recipe_ids,
        recipe_names=recipe_names,
        ingredient_lists=ingredient_lists,
        ingredient_sets=ingredient_sets,
        postings=postings,
    )


def candidate_indices(
    corpus: RecipeCorpusIndex,
    pantry_terms: list[str],
) -> list[int]:
    """Recipe indexes that share at least one pantry ingredient token."""
    if not pantry_terms:
        return []
    hits: set[int] = set()
    for term in pantry_terms:
        posting = corpus.postings.get(term)
        if posting:
            hits.update(posting)
    return list(hits)
