# Binary relevance rubric (PantrySearch)

Use this for **all** human judgments. Labels are **binary only**: `1` = relevant, `0` = not relevant.

Do **not** use a fixed ingredient-coverage percentage as the decision rule. Coverage can inform your judgment, but usefulness is broader.

## Decision question

> Given only the listed pantry ingredients (plus ordinary pantry staples like salt, pepper, oil, water), would a typical home cook find this recipe a **useful, sensible result** for this pantry query?

## Mark `1` (relevant) when most of these hold

- The recipe is a **plausible meal or dish** for the pantry scenario (breakfast, dinner, salad, etc.), not an unrelated prep note or single-ingredient trick unless that is clearly what the pantry suggests.
- The pantry ingredients are **central or clearly usable** in the dish (not a token mention while the dish is really about something else).
- Missing items are **few / easy** for a normal kitchen (staples, common seasonings), or the recipe still works as a reasonable “almost makeable” dish.
- Instructions and ingredients describe something a person would actually want to cook from this pantry.

## Mark `0` (not relevant) when any of these dominate

- The recipe only weakly overlaps the pantry and would require a **shopping trip** for the real character of the dish.
- The hit is a **degenerate / trivial** match (e.g. “how to peel garlic” when the pantry was a full dinner list).
- The dish concept is **mismatched** to the pantry (wrong protein, wrong cuisine intent, dessert when the pantry is a savory dinner, etc.).
- You would be **disappointed** to see this in the top results for that pantry.

## Practical tips

- Read: pantry query → recipe name → required ingredients → minutes/tags → short instructions.
- Staples (salt, pepper, oil, water, basic flour/sugar/butter when clearly seasoning/structure) may be assumed available — same idea as the app’s staple list.
- When unsure, ask: “Would I cook this tonight with what I have?” If no → `0`.
- Do **not** look up which algorithm retrieved the recipe. Sheets are blinded on purpose.
- Do **not** invent labels for recipes you did not read.

## Out of scope for this label

- Taste preference alone (“I hate cilantro”) — judge usefulness for a typical cook, not personal taste.
- Exact coverage thresholds (e.g. “must be ≥70%”) — not allowed as a hard rule.
