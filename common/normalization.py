"""
Shared ingredient normalization and pantry-staple rules.

Andrew's preprocessing and Ethan's rankers should all use these helpers so
BM25 and ingredient-aware methods stay comparable.

Matching limitation (coordinate with Andrew — do not patch only in rankers):
normalization is string-level cleanup only. Exact equality is required after
normalize, so query ``"chicken"`` does not match recipe ``"chicken breast"``.
If we add aliases, stems, or hierarchy expansion, implement them here (or in
preprocessing that writes ``recipes.jsonl``) so both rankers stay aligned.
"""

from __future__ import annotations

import re

# Common pantry staples often ignored when counting "missing" ingredients.
# Keep this list small and shared; extend only with team agreement.
PANTRY_STAPLES: frozenset[str] = frozenset(
    {
        "salt",
        "pepper",
        "black pepper",
        "water",
        "oil",
        "olive oil",
        "vegetable oil",
        "sugar",
        "butter",
        "flour",
        "garlic powder",
        "onion powder",
    }
)

_WHITESPACE_RE = re.compile(r"\s+")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9\s]")

# Light alias map (from Momo's frontend work); keep shared so rankers + UI agree.
INGREDIENT_ALIASES: dict[str, str] = {
    "tomatoes": "tomato",
    "eggs": "egg",
    "onions": "onion",
    "carrots": "carrot",
    "bananas": "banana",
    "cucumbers": "cucumber",
    "lemons": "lemon",
    "scallions": "green onion",
    "green onions": "green onion",
    "tortillas": "tortilla",
    "chickpea": "chickpeas",
    "lentil": "lentils",
}


def normalize_ingredient(ingredient: str) -> str:
    """
    Normalize one ingredient string for matching.

    Rules (MVP):
    - lowercase
    - strip punctuation
    - collapse whitespace
    - apply shared aliases (plurals / simple synonyms)
    """
    text = ingredient.strip().lower()
    text = _NON_ALNUM_RE.sub(" ", text)
    text = _WHITESPACE_RE.sub(" ", text).strip()
    return INGREDIENT_ALIASES.get(text, text)


def normalize_ingredients(ingredients: list[str]) -> list[str]:
    """Normalize a list and drop empty strings."""
    return [item for item in (normalize_ingredient(x) for x in ingredients) if item]


def is_pantry_staple(ingredient: str) -> bool:
    """Return True if the (normalized) ingredient is a shared pantry staple."""
    return normalize_ingredient(ingredient) in PANTRY_STAPLES


def non_staple_ingredients(ingredients: list[str]) -> list[str]:
    """Return normalized ingredients excluding shared pantry staples."""
    return [item for item in normalize_ingredients(ingredients) if item not in PANTRY_STAPLES]
