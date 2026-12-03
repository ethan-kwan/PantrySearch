"""
Streamlit interface for PantrySearch.

Owner: Momo

Responsibilities:
- Let users enter available pantry ingredients (MVP: no free-text box)
- Call the shared ``common.interfaces.search`` entry point (Ethan)
- Display ranked recipes for BM25 and/or ingredient-aware ranking
- During early development, may load ``data/sample/recipes.jsonl``
"""

from __future__ import annotations

import streamlit as st

from common.interfaces import SearchQuery, search


def main() -> None:
    """Render the PantrySearch UI (placeholder layout)."""
    st.title("PantrySearch")
    st.write(
        "Ingredient-aware recipe search. "
        "Enter the ingredients you have, then compare ranking methods."
    )

    ingredients_text = st.text_area(
        "Available ingredients (comma-separated)",
        placeholder="chicken, rice, garlic, onion",
    )
    method = st.selectbox("Ranking method", ["ingredient_aware", "bm25"])
    top_k = st.slider("Number of results", min_value=1, max_value=20, value=5)

    if st.button("Search"):
        ingredients = [item.strip() for item in ingredients_text.split(",") if item.strip()]
        query: SearchQuery = {"ingredients": ingredients, "text": None}
        # Placeholder: ranking teammates will implement search() later.
        try:
            results = search(query=query, method=method, top_k=top_k)
        except NotImplementedError as exc:
            st.warning(str(exc))
            return

        for rank, result in enumerate(results, start=1):
            st.subheader(f"{rank}. {result['name']}")
            st.write(
                f"Score: {result['score']:.3f} | "
                f"Coverage: {result['coverage']:.3f} | "
                f"Missing: {len(result['missing_ingredients'])}"
            )


if __name__ == "__main__":
    main()
