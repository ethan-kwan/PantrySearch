"""Shared ingredient normalization and pantry-staple rules."""
from __future__ import annotations
import re

PANTRY_STAPLES: frozenset[str] = frozenset({
    "salt", "pepper", "black pepper", "water", "oil", "olive oil",
    "vegetable oil", "sugar", "butter", "flour", "garlic powder", "onion powder",
})

_WHITESPACE_RE = re.compile(r"\s+")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9\s]")

# Existing frontend aliases, plus common variations in Food.com.
INGREDIENT_ALIASES: dict[str, str] = {
    "tomatoes": "tomato", "eggs": "egg", "onions": "onion",
    "carrots": "carrot", "bananas": "banana", "cucumbers": "cucumber",
    "lemons": "lemon", "scallions": "green onion", "green onions": "green onion",
    "tortillas": "tortilla", "chickpea": "chickpeas", "lentil": "lentils",
    "scallion": "green onion", "spring onion": "green onion", "spring onions": "green onion",
    "garlic clove": "garlic", "garlic cloves": "garlic", "fresh garlic": "garlic",
    "clove of garlic": "garlic", "cloves of garlic": "garlic",
    "large egg": "egg", "large eggs": "egg", "medium eggs": "egg", "medium egg": "egg",
    "small eggs": "egg", "small egg": "egg", "egg whites": "egg white", "egg yolks": "egg yolk",
    "ground black pepper": "black pepper", "fresh ground black pepper": "black pepper",
    "freshly ground black pepper": "black pepper", "fresh ground pepper": "black pepper",
    "freshly ground pepper": "black pepper", "cracked black pepper": "black pepper",
    "table salt": "salt", "fine salt": "salt", "corn starch": "cornstarch",
    "plain flour": "all purpose flour", "evoo": "extra virgin olive oil",
    "confectioners sugar": "powdered sugar", "confectioner s sugar": "powdered sugar",
    "icing sugar": "powdered sugar", "granulated sugar": "white sugar",
    "bicarbonate of soda": "baking soda", "sodium bicarbonate": "baking soda",
    "fresh parsley": "parsley", "fresh cilantro": "cilantro", "coriander leaves": "cilantro",
    "fresh basil": "basil", "fresh mint": "mint", "fresh ginger": "ginger", "ginger root": "ginger",
    "fresh ginger root": "ginger", "fresh lemon juice": "lemon juice", "fresh lime juice": "lime juice",
    "freshly squeezed lemon juice": "lemon juice", "freshly squeezed lime juice": "lime juice",
    "fresh orange juice": "orange juice", "garbanzo bean": "chickpeas", "garbanzo beans": "chickpeas",
    "aubergine": "eggplant", "aubergines": "eggplant", "eggplants": "eggplant",
    "courgette": "zucchini", "courgettes": "zucchini", "zucchinis": "zucchini",
    "bell peppers": "bell pepper", "red bell peppers": "red bell pepper",
    "green bell peppers": "green bell pepper", "yellow bell peppers": "yellow bell pepper",
    "parmesan": "parmesan cheese", "cheddar": "cheddar cheese", "mozzarella": "mozzarella cheese",
    "feta": "feta cheese", "minced beef": "ground beef", "beef mince": "ground beef",
    "minced pork": "ground pork", "minced turkey": "ground turkey", "minced chicken": "ground chicken",
    "chicken breasts": "chicken breast", "chicken thighs": "chicken thigh", "chicken wings": "chicken wing",
    "boneless skinless chicken breasts": "boneless skinless chicken breast",
    "skinless boneless chicken breast": "boneless skinless chicken breast",
    "skinless boneless chicken breasts": "boneless skinless chicken breast",
    "potatoes": "potato", "sweet potatoes": "sweet potato", "cherry tomatoes": "cherry tomato",
    "bay leaves": "bay leaf", "green beans": "green bean", "string beans": "green bean",
    "string bean": "green bean", "snow peas": "snow pea", "mushrooms": "mushroom",
    "walnuts": "walnut", "pecans": "pecan", "almonds": "almond", "peanuts": "peanut",
    "cashews": "cashew", "raisins": "raisin", "blueberries": "blueberry",
    "strawberries": "strawberry", "raspberries": "raspberry", "cranberries": "cranberry",
    "apples": "apple", "limes": "lime", "shallots": "shallot", "leeks": "leek",
    "sesame seeds": "sesame seed", "shrimps": "shrimp",
    "soya sauce": "soy sauce", "pure vanilla extract": "vanilla extract",
}


def normalize_ingredient(ingredient: str) -> str:
    """Normalize one whole ingredient without merging different food types."""
    text = ingredient.strip().lower()
    text = _NON_ALNUM_RE.sub(" ", text)
    text = _WHITESPACE_RE.sub(" ", text).strip()
    return INGREDIENT_ALIASES.get(text, text)


def normalize_ingredients(ingredients: list[str]) -> list[str]:
    result = []
    for ingredient in ingredients:
        item = normalize_ingredient(ingredient)
        # Food.com often stores both seasonings as one ingredient.
        combo = re.fullmatch(r"((?:kosher |sea |table )?salt) (?:and )?((?:freshly |fresh )?(?:ground )?(?:black )?pepper)", item)
        if combo:
            result.extend([normalize_ingredient(combo[1]), normalize_ingredient(combo[2])])
        elif item:
            result.append(item)
    return result


def is_pantry_staple(ingredient: str) -> bool:
    return normalize_ingredient(ingredient) in PANTRY_STAPLES


def non_staple_ingredients(ingredients: list[str]) -> list[str]:
    return [item for item in normalize_ingredients(ingredients) if item not in PANTRY_STAPLES]
