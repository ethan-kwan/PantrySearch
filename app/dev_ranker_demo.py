"""
Temporary local ranking demo for Ethan (does not replace Momo's Streamlit app).

Loads ``data/sample/recipes.jsonl`` and calls ``common.interfaces.search`` so we
can interactively compare BM25 vs ingredient-aware ranking during development.

Launch from the repo root (with the project venv activated):

    streamlit run app/dev_ranker_demo.py
"""

from __future__ import annotations

# Streamlit puts ``app/`` on sys.path; make the repo root importable first.
from path_setup import ensure_repo_root

ensure_repo_root()

import streamlit as st

from common.interfaces import Recipe, SearchQuery, SearchResult, search
from common.io import SAMPLE_RECIPES_PATH, load_processed_recipes
from common.normalization import PANTRY_STAPLES
from common.pantry_fit import normalized_unique_ingredients


@st.cache_data
def _load_sample_recipes():
    return load_processed_recipes(SAMPLE_RECIPES_PATH)


def _format_display_fields(
    result: SearchResult,
    recipe: Recipe,
) -> dict[str, object]:
    """
    Build display-only labels from SearchResult + full recipe ingredients.

    Does not change ranking or the SearchResult contract.
    - matched display: typed pantry hits + assumed staples (staples marked *)
    - total list: every recipe ingredient tagged available / missing
    - matched_count / total_count mirrors staple-aware coverage
    """
    recipe_terms = normalized_unique_ingredients(list(recipe.get("ingredients", [])))
    explicit = set(result["matched_ingredients"])
    missing = set(result["missing_ingredients"])

    # Explicit pantry hits first (no asterisk); then assumed staples (*).
    matched_display: list[str] = [ing for ing in recipe_terms if ing in explicit]
    for ing in recipe_terms:
        if ing in explicit or ing in missing:
            continue
        if ing in PANTRY_STAPLES:
            matched_display.append(f"{ing}*")

    total_lines: list[str] = []
    available_count = 0
    for ing in recipe_terms:
        if ing in missing:
            total_lines.append(f"{ing} (missing)")
        elif ing in explicit:
            total_lines.append(f"{ing} (available)")
            available_count += 1
        elif ing in PANTRY_STAPLES:
            total_lines.append(f"{ing} (available*)")
            available_count += 1
        else:
            # Should not happen if SearchResult matches pantry_fit, but be safe.
            total_lines.append(f"{ing} (missing)")

    total_count = len(recipe_terms)
    return {
        "matched_display": matched_display,
        "total_lines": total_lines,
        "available_count": available_count,
        "total_count": total_count,
        "missing_count": len(result["missing_ingredients"]),
    }


def main() -> None:
    st.title("PantrySearch — ranking demo (dev)")
    st.caption(
        "Temporary development UI using the synthetic sample corpus. "
        "Momo owns ``app/streamlit_app.py`` for the real frontend. "
        "Ingredients marked with * are assumed pantry staples."
    )

    recipes = _load_sample_recipes()
    recipes_by_id = {str(r["recipe_id"]): r for r in recipes}
    st.write(f"Loaded **{len(recipes)}** sample recipes from `{SAMPLE_RECIPES_PATH}`.")

    ingredients_text = st.text_area(
        "Available pantry ingredients (comma-separated)",
        value="pasta, tomato, garlic, olive oil",
        placeholder="chicken breast, rice, garlic, onion",
    )
    method = st.selectbox("Ranking method", ["ingredient_aware", "bm25"])
    top_k = st.slider("Number of results", min_value=1, max_value=20, value=5)

    if st.button("Search", type="primary"):
        ingredients = [item.strip() for item in ingredients_text.split(",") if item.strip()]
        query: SearchQuery = {"ingredients": ingredients, "text": None}
        results = search(query=query, method=method, top_k=top_k, recipes=recipes)

        if not results:
            st.warning("No overlapping recipes found for that pantry.")
            return

        for rank, result in enumerate(results, start=1):
            recipe = recipes_by_id.get(str(result["recipe_id"]))
            if recipe is None:
                st.warning(f"Missing recipe record for {result['recipe_id']}")
                continue

            display = _format_display_fields(result, recipe)
            available_count = int(display["available_count"])
            total_count = int(display["total_count"])
            ratio = (available_count / total_count) if total_count else 0.0

            st.subheader(f"{rank}. {result['name']}")
            st.write(
                f"**score:** {result['score']:.4f} · "
                f"**coverage:** {result['coverage']:.1%} "
                f"({available_count}/{total_count}) · "
                f"**missing count:** {display['missing_count']}"
            )
            st.caption(
                f"matched/total = {available_count}/{total_count} = {ratio:.1%} "
                f"(should match coverage {result['coverage']:.1%})"
            )
            st.write(
                "**matched (explicit + assumed staples*):** "
                + (", ".join(display["matched_display"]) or "—")
            )
            st.write("**total ingredients:**")
            for line in display["total_lines"]:
                st.write(f"- {line}")
            st.write(
                "**missing (non-staples):** "
                + (", ".join(result["missing_ingredients"]) or "—")
            )
            st.divider()


if __name__ == "__main__":
    main()
