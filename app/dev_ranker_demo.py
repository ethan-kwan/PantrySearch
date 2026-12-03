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

import html

import streamlit as st

from common.interfaces import Recipe, SearchQuery, SearchResult, search
from common.io import SAMPLE_RECIPES_PATH, load_processed_recipes
from common.normalization import PANTRY_STAPLES
from common.pantry_fit import normalized_unique_ingredients
from ranking.ingredient_ranker import (
    DEFAULT_COVERAGE_WEIGHT,
    DEFAULT_MISSING_PENALTY,
)


@st.cache_data
def _load_sample_recipes():
    return load_processed_recipes(SAMPLE_RECIPES_PATH)


def _format_display_fields(
    result: SearchResult,
    recipe: Recipe,
) -> dict[str, object]:
    """Build display-only labels from SearchResult + full recipe ingredients."""
    recipe_terms = normalized_unique_ingredients(list(recipe.get("ingredients", [])))
    explicit = set(result["matched_ingredients"])
    missing = set(result["missing_ingredients"])

    # Explicit pantry hits, then assumed staples marked with *.
    matched_labels: list[str] = [ing for ing in recipe_terms if ing in explicit]
    for ing in recipe_terms:
        if ing in explicit or ing in missing:
            continue
        if ing in PANTRY_STAPLES:
            matched_labels.append(f"{ing}*")

    matched_html_parts = [html.escape(label) for label in matched_labels]
    missing_html_parts = [
        f'<span style="color:#c62828">{html.escape(ing)}</span>'
        for ing in recipe_terms
        if ing in missing
    ]

    # Coverage numerator: everything not in the non-staple missing set
    # (typed pantry matches + assumed staples).
    available_count = sum(1 for ing in recipe_terms if ing not in missing)
    total_count = len(recipe_terms)
    missing_count = len(result["missing_ingredients"])
    return {
        "matched_html": ", ".join(matched_html_parts) if matched_html_parts else "—",
        "missing_html": ", ".join(missing_html_parts) if missing_html_parts else "—",
        "matched_count": len(matched_labels),
        "available_count": available_count,
        "total_count": total_count,
        "missing_count": missing_count,
    }


def _render_result_card(
    rank: int,
    result: SearchResult,
    recipe: Recipe,
    method: str,
) -> None:
    display = _format_display_fields(result, recipe)
    available_count = int(display["available_count"])
    total_count = int(display["total_count"])
    missing_count = int(display["missing_count"])
    matched_count = int(display["matched_count"])
    coverage_value = available_count / total_count if total_count else 0.0

    st.subheader(f"{rank}. {result['name']}")
    st.markdown(
        f"**Matched ({matched_count}):** {display['matched_html']}",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"**Missing ({missing_count}):** {display['missing_html']}",
        unsafe_allow_html=True,
    )

    st.write("")
    if total_count:
        st.markdown(
            f"**Coverage:** {available_count} / {total_count} = {coverage_value:.1%}"
        )
    else:
        st.markdown("**Coverage:** 0 / 0 = 0.0%")

    if method == "ingredient_aware":
        weighted_coverage = DEFAULT_COVERAGE_WEIGHT * coverage_value
        st.markdown(
            f"**Score:** {weighted_coverage:.4f} − "
            f"{DEFAULT_MISSING_PENALTY:g} × {missing_count} = "
            f"{result['score']:.4f}"
        )
    else:
        st.markdown(f"**BM25 score:** {result['score']:.4f}")

    st.divider()


def main() -> None:
    st.title("PantrySearch — ranking demo (dev)")
    st.caption(
        "Temporary development UI using the synthetic sample corpus. "
        "Momo owns ``app/streamlit_app.py`` for the real frontend. "
        "UI build: matched/missing lists + coverage/score formulas."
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

    run_search = st.button("Search", type="primary")
    if run_search:
        ingredients = [
            item.strip() for item in ingredients_text.split(",") if item.strip()
        ]
        query: SearchQuery = {"ingredients": ingredients, "text": None}
        st.session_state["demo_method"] = method
        st.session_state["demo_results"] = search(
            query=query,
            method=method,
            top_k=top_k,
            recipes=recipes,
        )

    results = st.session_state.get("demo_results")
    active_method = st.session_state.get("demo_method", method)

    if results is None:
        st.info("Enter pantry ingredients and click **Search**.")
        return

    if not results:
        st.warning("No overlapping recipes found for that pantry.")
        return

    st.markdown(
        '<p style="font-size:0.9rem;margin:0.25rem 0 0.75rem 0">'
        "<strong>Legend:</strong> "
        '<span style="color:#c62828">red</span> = missing non-staple ingredient; '
        "<code>*</code> = assumed pantry staple (counts as available for coverage)."
        "</p>",
        unsafe_allow_html=True,
    )

    for rank, result in enumerate(results, start=1):
        recipe = recipes_by_id.get(str(result["recipe_id"]))
        if recipe is None:
            st.warning(f"Missing recipe record for {result['recipe_id']}")
            continue
        _render_result_card(rank, result, recipe, active_method)


if __name__ == "__main__":
    main()
