"""
Temporary local ranking demo for Ethan (does not replace Momo's Streamlit app).

Loads ``data/sample/recipes.jsonl`` and calls ``common.interfaces.search`` so we
can interactively compare BM25 vs ingredient-aware ranking during development.

Launch from the repo root:

    streamlit run app/dev_ranker_demo.py
"""

from __future__ import annotations

import streamlit as st

from common.interfaces import SearchQuery, search
from common.io import SAMPLE_RECIPES_PATH, load_processed_recipes


@st.cache_data
def _load_sample_recipes():
    return load_processed_recipes(SAMPLE_RECIPES_PATH)


def main() -> None:
    st.title("PantrySearch — ranking demo (dev)")
    st.caption(
        "Temporary development UI using the synthetic sample corpus. "
        "Momo owns ``app/streamlit_app.py`` for the real frontend."
    )

    recipes = _load_sample_recipes()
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
            st.subheader(f"{rank}. {result['name']}")
            st.write(
                f"**score:** {result['score']:.4f} · "
                f"**coverage:** {result['coverage']:.1%} · "
                f"**missing count:** {len(result['missing_ingredients'])}"
            )
            st.write(f"**matched:** {', '.join(result['matched_ingredients']) or '—'}")
            st.write(f"**missing:** {', '.join(result['missing_ingredients']) or '—'}")
            st.divider()


if __name__ == "__main__":
    main()
