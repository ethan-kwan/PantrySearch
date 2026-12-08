from __future__ import annotations

from collections import Counter
from path_setup import ensure_repo_root

ensure_repo_root()

import streamlit as st

from common.interfaces import SearchQuery, search
from common.io import (
    DEFAULT_PROCESSED_PATH,
    SAMPLE_RECIPES_PATH,
    load_processed_recipes,
)
from common.normalization import PANTRY_STAPLES
from common.pantry_fit import normalized_unique_ingredients
from ranking.bm25_ranker import build_bm25_index
from ranking.corpus_index import build_corpus_index

# Quick-add chips only (full vocab / big selectbox makes pantry edits sluggish).
QUICK_ADD_LIMIT = 32

st.set_page_config(
    page_title="PantryPal",
    page_icon="🥕",
    layout="wide",
)

# ==================== STYLING ====================

st.markdown("""
<style>

.stApp {
    background: #f3f2e8;
    color: #193d30;
}

.block-container {
    max-width: 1400px;

}

[data-testid="stHeader"] {
    background: transparent;
}

.stApp, .stApp p, .stApp label {
    color: #193d30;
}

/* Left introduction */

.intro {
    padding: 24px 0;
}

.eyebrow {
    color: #b85d43;
    letter-spacing: 3px;
    font-size: 13px;
    font-weight: 700;
}

.intro h1 {
    font-family: Georgia, serif;
    font-size: clamp(42px, 5vw, 76px);
    line-height: 1.04;
    color: #193d30;
    letter-spacing: -2px;
    margin: 20px 0;
}

.intro p {
    font-size: 21px;
    color: #71796f;
    line-height: 1.7;
    max-width: 440px;
}

/* Green header */

.hero {
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(
            circle at 2px 2px,
            #ffffff20 1.5px,
            transparent 2px
        ) 0 0 / 24px 24px,
        linear-gradient(120deg, #194535, #32664f);
    padding: 42px 28px;
    border-radius: 25px 25px 0 0;
    min-height: 175px;
}

.hero h2 {
    font-family: Georgia, serif;
    color: white;
    font-size: 32px;
    position: relative;
    z-index: 1;
    margin: 15px 0;
}

.hero .eyebrow {
    color: #d3e3a5;
}

.tomato {
    position: absolute;
    right: 12px;
    top: 15px;
    width: 145px;
    opacity: .85;
}

/* Main panel */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #fffefa;
    border: 1px solid #dedfd5;
    border-radius: 24px;
}

/* Shared control dimensions */

:root {
    --control-height: 65px;
    --control-radius: 15px;
    --control-gap: 10px;
}

/* Section headings */

.section-heading {
    font-size: 16px;
    font-weight: 700;
    color: #193d30;
    margin: 0;
    padding-bottom: 12px;
    line-height: 1.4;
}

.section-spacer {
    height: 24px;
}

/* Equal section widths and spacing */

.st-key-ingredients_section,
.st-key-ranking_section {
    width: 100% !important;
    max-width: none !important;
    align-self: stretch !important;
    gap: 8px !important;
}

.st-key-ingredients_section [data-testid="stVerticalBlock"],
.st-key-ranking_section [data-testid="stVerticalBlock"] {
    width: 100% !important;
    max-width: none !important;
    gap: 8px !important;
}

/* Ingredient search bar */

.st-key-ingredients_section [data-testid="stElementContainer"],
.st-key-ingredients_section [data-testid="stTextInput"],
.st-key-ingredients_section [data-testid="stTextInput"] > div {
    width: 100% !important;
    max-width: none !important;
}

.stTextInput [data-baseweb="input"] {
    width: 100% !important;
    max-width: none !important;
    height: var(--control-height) !important;
    min-height: var(--control-height) !important;
    max-height: var(--control-height) !important;
    background: #ffffff !important;
    border: 1px solid #c8d1c7 !important;
    border-radius: var(--control-radius) !important;
    box-sizing: border-box !important;
    overflow: hidden;
}

.stTextInput [data-baseweb="input"]:focus-within {
    border-color: #527661 !important;
}

.stTextInput input {
    width: 100% !important;
    height: 100% !important;
    font-size: 17px !important;
    color: #193d30 !important;
    padding: 0 16px !important;
    box-sizing: border-box !important;
}

/* Priority buttons: full-width row */

.st-key-ranking_section [data-testid="stHorizontalBlock"] {
    display: grid !important;
    grid-template-columns:
        minmax(0, 1fr) minmax(0, 1fr) !important;
    gap: var(--control-gap) !important;
    width: 100% !important;
    max-width: none !important;
    padding: 0 !important;
    margin: 0 !important;
    align-items: stretch !important;
}

/* Equal-width priority columns */

.st-key-ranking_section [data-testid="stColumn"] {
    width: 100% !important;
    min-width: 0 !important;
    max-width: none !important;
    padding: 0 !important;
    margin: 0 !important;
}

/* Expand all button wrappers */

.st-key-ranking_section [data-testid="stElementContainer"],
.st-key-ranking_section [data-testid="stButton"],
.st-key-ingredient_aware,
.st-key-bm25_matching {
    width: 100% !important;
    max-width: none !important;
    min-width: 0 !important;
    align-self: stretch !important;
}

/* Priority button sizing */

.st-key-ranking_section button {
    width: 100% !important;
    max-width: none !important;
    min-width: 0 !important;

    height: var(--control-height) !important;
    min-height: var(--control-height) !important;
    max-height: var(--control-height) !important;

    border-radius: var(--control-radius) !important;
    border: 1px solid #d8dcd2 !important;

    background: #fffefa !important;
    color: #193d30 !important;

    padding: 0 10px !important;
    margin: 0 !important;

    box-sizing: border-box !important;

    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}

/* Priority button text */

.st-key-ranking_section button * {
    color: #193d30 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    text-align: center !important;
    line-height: 1.3 !important;
    margin: 0 !important;
}

/* Selected priority button */

.st-key-ranking_section button[kind="primary"],
.st-key-ranking_section button[data-testid="stBaseButton-primary"] {
    background: #eff4e9 !important;
    border: 1px solid #527661 !important;
    box-shadow: inset 4px 0 #d77e5b !important;
}

/* Priority button hover */

.st-key-ranking_section button:hover {
    background: #eff4e9 !important;
    border-color: #527661 !important;
}

/* Find my recipes button */

.st-key-find_recipes,
.st-key-find_recipes [data-testid="stButton"] {
    width: 100% !important;
    max-width: none !important;
}

.st-key-find_recipes button {
    width: 100% !important;
    min-height: 48px !important;
    background: #1D4B39 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
}

.st-key-find_recipes button * {
    color: #FFFFFF !important;
    font-size: 16px !important;
    font-weight: 600 !important;
}

.st-key-find_recipes button:hover {
    background: #1D4B39 !important;
}

/* Recipe results */

.stProgress [role="progressbar"] > div {
    background: #527661 !important;
}

.recipe-meta {
    font-size: 14px;
    color: #71796f;
    margin-bottom: 12px;
}

.recipe-tag {
    display: inline-block;
    background: #e8ede4;
    color: #244b37;
    padding: 5px 12px;
    border-radius: 20px;
    font-size: 12px;
    margin-right: 6px;
    margin-bottom: 8px;
}

/* Readable inputs and pantry chips */
.stSelectbox [data-baseweb="select"] > div, .stSelectbox input, .stTextInput input, .stTextInput [data-baseweb="base-input"] {
    background: #ffffff !important;
    color: #193d30 !important;
    -webkit-text-fill-color: #193d30 !important;
    caret-color: #193d30 !important;
}
.stTextInput input::placeholder { color: #68766d !important; -webkit-text-fill-color: #68766d !important; opacity: 1; }
.st-key-ingredients_section button { background: #eff4e9 !important; color: #193d30 !important; border: 1px solid #c8d1c7 !important; border-radius: 20px !important; }
.st-key-ingredients_section button * { color: #193d30 !important; }

/* Keep recipe result body text readable; avoid alert/chip styling on lists */
[data-testid="stVerticalBlockBorderWrapper"] p,
[data-testid="stVerticalBlockBorderWrapper"] li,
[data-testid="stVerticalBlockBorderWrapper"] span,
[data-testid="stVerticalBlockBorderWrapper"] div {
    color: #193d30 !important;
    -webkit-text-fill-color: #193d30 !important;
    background: transparent !important;
    box-shadow: none !important;
}

/* Helper captions — higher contrast on cream UI */
[data-testid="stCaption"],
[data-testid="stCaption"] p,
.stCaption,
.stCaption p {
    color: #244b37 !important;
    opacity: 1 !important;
    font-size: 14px !important;
    font-weight: 500 !important;
}

/* Sidebar dataset controls — white text on dark green */
[data-testid="stSidebar"] {
    background: #194535 !important;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #ffffff !important;
    opacity: 1 !important;
}
[data-testid="stSidebar"] [data-testid="stCaption"],
[data-testid="stSidebar"] [data-testid="stCaption"] p {
    color: #e4efd8 !important;
    font-size: 13px !important;
    font-weight: 500 !important;
}

/* Override broad result text rules for the search button in every state. */
[data-testid="stVerticalBlockBorderWrapper"] .st-key-find_recipes button,
[data-testid="stVerticalBlockBorderWrapper"] .st-key-find_recipes button * {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}
[data-testid="stVerticalBlockBorderWrapper"] .st-key-find_recipes button {
    background: #b4cb81 !important;
}
[data-testid="stVerticalBlockBorderWrapper"] .st-key-find_recipes button:hover {
    background: #a5bd79 !important;
}
.st-key-find_recipes button:focus-visible {
    outline: 3px solid #527661 !important;
    outline-offset: 3px;
}
.st-key-pantry_chips button {
    background: #e8ede4 !important;
    border-radius: 999px !important;
    min-height: 36px !important;
}
.st-key-pantry_chips button:hover {
    background: #d6e5cf !important;
}
.st-key-staple_chips button[kind="primary"],
.st-key-staple_chips button[data-testid="stBaseButton-primary"] {
    background: #dcebd5 !important;
    border: 1px solid #527661 !important;
}
.st-key-staple_chips button[kind="secondary"],
.st-key-staple_chips button[data-testid="stBaseButton-secondary"] {
    background: #fffefa !important;
    border: 1px solid #d8dcd2 !important;
}

.st-key-ranking_section .st-key-find_recipes button,
.st-key-ranking_section .st-key-find_recipes button:hover {
    background: #1D4B39 !important;
    border: none !important;
    box-shadow: none !important;
}

.st-key-ranking_section .st-key-find_recipes button * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

# ==================== LOAD RECIPE DATA ====================

DATASET_FOODCOM = "Food.com (processed)"
DATASET_SAMPLE = "Sample (development)"


@st.cache_data(show_spinner="Loading recipes…")
def _load_recipes(path_str: str, _mtime_ns: int):
    return load_processed_recipes(path_str)


@st.cache_resource(show_spinner="Building BM25 index…")
def _cached_bm25_index(path_str: str, _mtime_ns: int):
    recipes_local = _load_recipes(path_str, _mtime_ns)
    return build_bm25_index(recipes_local)


@st.cache_resource(show_spinner="Preparing fast search index…")
def _cached_corpus_index(path_str: str, _mtime_ns: int, _version: int = 2):
    """Inverted ingredient index — same ranking, much faster candidate lookup."""
    del _version
    recipes_local = _load_recipes(path_str, _mtime_ns)
    return build_corpus_index(recipes_local)


@st.cache_resource(show_spinner=False)
def _cached_recipes_by_id(path_str: str, _mtime_ns: int):
    """recipe_id → Recipe map (avoid rebuilding on every Streamlit rerun)."""
    return {
        str(recipe["recipe_id"]): recipe
        for recipe in _load_recipes(path_str, _mtime_ns)
    }


foodcom_ready = DEFAULT_PROCESSED_PATH.exists()
sample_ready = SAMPLE_RECIPES_PATH.exists()

if not foodcom_ready and not sample_ready:
    st.error(
        "No recipe dataset found. Place Andrew's export at "
        f"`{DEFAULT_PROCESSED_PATH}` or keep `{SAMPLE_RECIPES_PATH}`."
    )
    st.stop()

default_dataset = DATASET_FOODCOM if foodcom_ready else DATASET_SAMPLE
dataset_options = []
if foodcom_ready:
    dataset_options.append(DATASET_FOODCOM)
if sample_ready:
    dataset_options.append(DATASET_SAMPLE)

with st.sidebar:
    st.markdown("### Dataset")
    dataset_choice = st.radio(
        "Corpus",
        dataset_options,
        index=dataset_options.index(default_dataset),
        help="Food.com is the evaluation corpus. Sample stays available for fast UI development.",
    )
    if dataset_choice == DATASET_FOODCOM:
        st.caption("Full processed Food.com JSONL (~231k recipes).")
    else:
        st.caption("Tiny synthetic corpus for local development.")

recipes_path = (
    DEFAULT_PROCESSED_PATH
    if dataset_choice == DATASET_FOODCOM
    else SAMPLE_RECIPES_PATH
)

try:
    recipes_mtime_ns = recipes_path.stat().st_mtime_ns
    recipes = _load_recipes(str(recipes_path), recipes_mtime_ns)
    corpus_index = _cached_corpus_index(str(recipes_path), recipes_mtime_ns)
except (OSError, ValueError) as error:
    st.error(f"Could not load recipe data: {error}")
    st.stop()

# BM25 Okapi structures are still built lazily on first BM25 search (cached).
recipes_by_id = _cached_recipes_by_id(str(recipes_path), recipes_mtime_ns)
corpus_label = (
    f"Food.com ({len(recipes):,} recipes)"
    if dataset_choice == DATASET_FOODCOM
    else f"sample corpus ({len(recipes)} recipes)"
)

METHOD_LABEL_TO_BACKEND = {
    "Ingredient-aware ranking": "ingredient_aware",
    "BM25": "bm25",
}

# ==================== RANKING SELECTION ====================

if "ranking_method" not in st.session_state:
    st.session_state.ranking_method = "Ingredient-aware ranking"


def select_ranking(method: str) -> None:
    st.session_state.ranking_method = method


def run_pantry_search(
    selected: list[str],
    method_label: str,
) -> list:
    """Run ranking once; caller stores results so UI toggles do not re-search."""
    backend_method = METHOD_LABEL_TO_BACKEND.get(method_label, "ingredient_aware")
    query: SearchQuery = {"ingredients": selected, "text": None}
    if backend_method == "bm25":
        bm25_index = _cached_bm25_index(str(recipes_path), recipes_mtime_ns)
        return search(
            query=query,
            method=backend_method,  # type: ignore[arg-type]
            top_k=20,
            recipes=recipes,
            bm25_index=bm25_index,
            corpus_index=corpus_index,
        )
    return search(
        query=query,
        method=backend_method,  # type: ignore[arg-type]
        top_k=20,
        recipes=recipes,
        corpus_index=corpus_index,
    )


def display_matched_ingredients(result, recipe) -> list[str]:
    """Explicit pantry hits plus assumed staples (*), aligned with backend coverage."""
    explicit = set(result["matched_ingredients"])
    missing = set(result["missing_ingredients"])
    terms = normalized_unique_ingredients(list(recipe.get("ingredients", [])))
    labels: list[str] = [ing for ing in terms if ing in explicit]
    for ing in terms:
        if ing in explicit or ing in missing:
            continue
        if ing in PANTRY_STAPLES:
            labels.append(f"{ing}*")
    return labels


@st.cache_data(show_spinner=False)
def popular_ingredient_options(path_str, mtime_ns, limit: int = QUICK_ADD_LIMIT):
    """Top corpus ingredients (already normalized in processed JSONL / shared helpers)."""
    counts: Counter[str] = Counter()
    for recipe in _load_recipes(path_str, mtime_ns):
        counts.update(
            normalized_unique_ingredients(list(recipe.get("ingredients", [])))
        )
    # Prefer non-staples for quick-add; staples have their own control.
    picks: list[str] = []
    for name, _count in counts.most_common(limit * 3):
        if name in PANTRY_STAPLES:
            continue
        picks.append(name)
        if len(picks) >= limit:
            break
    return picks


# ==================== SESSION PANTRY ====================
if "pantry" not in st.session_state:
    st.session_state.pantry = sorted(PANTRY_STAPLES)
if st.session_state.ranking_method == "Keyword matching":
    st.session_state.ranking_method = "BM25"


def add_typed_ingredients(raw: str) -> None:
    """Add comma-separated pantry items via shared normalization.

    Do not clear widget keys here — Streamlit forbids mutating an active
    widget's session_state key after instantiate; the form uses clear_on_submit.
    """
    for ingredient in normalized_unique_ingredients(
        [x.strip() for x in raw.split(",") if x.strip()]
    ):
        if ingredient not in st.session_state.pantry:
            st.session_state.pantry.append(ingredient)


def add_quick_pick() -> None:
    ingredient = st.session_state.get("quick_add_pill")
    if ingredient and ingredient not in st.session_state.pantry:
        st.session_state.pantry.append(ingredient)
    st.session_state.quick_add_pill = None


def remove_pantry_item(ingredient: str) -> None:
    st.session_state.pantry = [
        item for item in st.session_state.pantry if item != ingredient
    ]


def toggle_staple(ingredient: str) -> None:
    if ingredient in st.session_state.pantry:
        remove_pantry_item(ingredient)
    else:
        st.session_state.pantry.append(ingredient)


@st.fragment
def render_pantry_controls(path_str: str, mtime_ns: int) -> None:
    """Lightweight pantry editor: few widgets, fragment-scoped reruns."""
    staples = sorted(PANTRY_STAPLES)
    quick_adds = popular_ingredient_options(path_str, mtime_ns)

    with st.form("pantry_add_form", clear_on_submit=True):
        typed = st.text_input(
            "Search or enter ingredients",
            placeholder="e.g. chicken, pasta, garlic",
            label_visibility="collapsed",
            key="ingredient_query",
        )
        submitted = st.form_submit_button(
            "+ Add ingredients",
            use_container_width=True,
        )
        if submitted:
            add_typed_ingredients(typed or "")
    st.caption(
        "Type ingredients (comma-separated), then Add. "
        "Uses the shared project normalizer (same as ranking)."
    )

    st.markdown("**Quick add (popular ingredients)**")
    st.pills(
        "Quick add",
        quick_adds,
        selection_mode="single",
        key="quick_add_pill",
        label_visibility="collapsed",
        on_change=add_quick_pick,
    )

    st.markdown("**Common pantry staples**")
    with st.container(key="staple_chips"):
        for start in range(0, len(staples), 3):
            columns = st.columns(3, gap="small")
            for column, ingredient in zip(columns, staples[start:start + 3]):
                with column:
                    selected = ingredient in st.session_state.pantry
                    st.button(
                        f"{ingredient}  ×" if selected else f"+ {ingredient}",
                        key=f"staple_chip_{ingredient}",
                        type="primary" if selected else "secondary",
                        help=f"{'Remove' if selected else 'Add'} {ingredient}",
                        on_click=toggle_staple,
                        args=(ingredient,),
                        use_container_width=True,
                    )
    st.caption("Click × to remove a staple, or + to add it back.")

    items = [item for item in st.session_state.pantry if item not in PANTRY_STAPLES]
    if items:
        st.markdown("**Your pantry**")
        st.caption("Click × on an ingredient to remove it.")
        with st.container(key="pantry_chips"):
            for start in range(0, len(items), 3):
                columns = st.columns(3, gap="small")
                for column, ingredient in zip(columns, items[start:start + 3]):
                    with column:
                        st.button(
                            f"{ingredient}  ×",
                            key=f"pantry_chip_{ingredient}",
                            help=f"Remove {ingredient} from pantry",
                            on_click=remove_pantry_item,
                            args=(ingredient,),
                            use_container_width=True,
                        )
    else:
        st.caption("No additional ingredients yet.")


@st.fragment
def render_ranking_controls() -> None:
    """Method toggle + Find — fragment-scoped so priority clicks stay snappy."""
    col1, col2 = st.columns([1, 1], gap="small")

    with col1:
        st.button(
            "Ingredient-aware ranking",
            key="ingredient_aware",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.ranking_method == "Ingredient-aware ranking"
                else "secondary"
            ),
            on_click=select_ranking,
            args=("Ingredient-aware ranking",),
        )

    with col2:
        st.button(
            "BM25",
            key="bm25_matching",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.ranking_method == "BM25"
                else "secondary"
            ),
            on_click=select_ranking,
            args=("BM25",),
        )

    if st.button(
        "Find my recipes　 →",
        key="find_recipes",
        type="primary",
        use_container_width=True,
    ):
        selected = list(st.session_state.pantry)
        method_label = st.session_state.ranking_method
        st.session_state.search = (selected, method_label)
        # Force a fresh ranking pass only when Find is clicked.
        st.session_state.pop("search_results", None)
        st.session_state.pop("search_results_key", None)
        st.rerun()


# ==================== MAIN LAYOUT ====================

left, right = st.columns([0.8, 1.2], gap="large")

# ==================== LEFT PANEL ====================

with left:
    st.markdown("""
<div class="intro">
<div class="eyebrow">YOUR KITCHEN, YOUR MENU</div>
<h1>What’s in your<br>kitchen?</h1>
<p>Add what you have on hand. We’ll find recipes that make the most of it.</p>
</div>
""", unsafe_allow_html=True)

    st.caption("PANTRYPAL · COOK SMARTER, WASTE LESS")

# ==================== RIGHT PANEL ====================

with right:
    with st.container(border=True):
        st.markdown("""
<div class="hero">
<div class="eyebrow">RECIPE MATCHMAKER</div>
<h2>Let’s make something good.</h2>
<svg class="tomato" viewBox="0 0 150 150">
<circle cx="75" cy="75" r="65" fill="none" stroke="#ffffff33"/>
<circle cx="75" cy="75" r="45" fill="none" stroke="#ffffff22"/>
<path d="M15 135Q25 80 63 85Q48 130 15 135" fill="#b4cb81"/>
<circle cx="89" cy="63" r="29" fill="#ed9675"/>
<path d="M89 37l-13 -8 4 12 -12 5 18 0 8 -10 12 5 -8 -10 2 -9z" fill="#a5bd79"/>
</svg>
</div>
""", unsafe_allow_html=True)

        st.markdown(
            '<div class="section-spacer"></div>',
            unsafe_allow_html=True,
        )

        with st.container(key="ingredients_section"):
            st.markdown(
                '<div class="section-heading">'
                '1　Your ingredients</div>',
                unsafe_allow_html=True,
            )
            render_pantry_controls(str(recipes_path), recipes_mtime_ns)

        with st.container(key="ranking_section"):
            st.markdown(
                '<div class="section-heading">'
                '2　Choose your priority</div>',
                unsafe_allow_html=True,
            )
            render_ranking_controls()


# ==================== RECIPE SEARCH (shared backend) ====================

if "search" in st.session_state:
    selected, method_label = st.session_state.search

    st.divider()
    st.subheader("Recipes for you")
    st.caption(
        f"{method_label} · {corpus_label} · * = assumed pantry staple"
    )

    if not selected:
        st.warning("Add some ingredients first.")
    else:
        results_key = (
            tuple(selected),
            method_label,
            str(recipes_path),
            recipes_mtime_ns,
        )
        if (
            st.session_state.get("search_results_key") != results_key
            or "search_results" not in st.session_state
        ):
            with st.spinner("Finding recipes…"):
                st.session_state.search_results = run_pantry_search(
                    selected, method_label
                )
            st.session_state.search_results_key = results_key

        results = st.session_state.search_results
        st.caption(f"{len(results)} matching recipes")

        if not results:
            st.info("No matching recipes. Try another ingredient.")
        else:
            for result in results:
                recipe = recipes_by_id.get(str(result["recipe_id"]))
                if recipe is None:
                    continue

                matched_display = display_matched_ingredients(result, recipe)
                missing = result["missing_ingredients"]
                coverage = result["coverage"]

                with st.container(border=True):
                    st.subheader(result["name"])
                    st.caption(
                        f"🕒 {recipe.get('minutes', 'Unknown')} minutes"
                        f" · score {result['score']:.4f}"
                    )

                    tags = recipe.get("tags", [])
                    if tags:
                        st.caption(" · ".join(tags))

                    st.write(f"**{coverage:.0%} ingredient match**")
                    st.progress(min(max(coverage, 0.0), 1.0))

                    match_col, missing_col = st.columns(2)

                    with match_col:
                        st.markdown(f"**✓ You have ({len(matched_display)})**")
                        if matched_display:
                            for ingredient in matched_display:
                                st.write(f"✓ {ingredient}")
                        else:
                            st.write("None")

                    with missing_col:
                        st.markdown(f"**Missing ingredients ({len(missing)})**")
                        if missing:
                            for ingredient in missing:
                                st.write(f"• {ingredient}")
                        else:
                            st.write("You have everything!")

                    with st.expander("View cooking instructions"):
                        st.write(
                            recipe.get(
                                "instructions",
                                "No instructions available.",
                            )
                        )
                        st.markdown("**Full ingredient list**")
                        for ingredient in recipe["ingredients"]:
                            st.write(f"• {ingredient}")
