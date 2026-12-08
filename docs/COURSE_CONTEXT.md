# Course context for PantrySearch (INFO 376)

Last reviewed: 2026-12-02  
Course notebooks were inspected in `../` (parent of this repo). **Do not copy notebooks into this repository.**

**Implementation note:** BM25 baseline now lives in `ranking/bm25_ranker.py` using `BM25Okapi` (k1=1.5, b=0.75) over whole-ingredient tokens, consistent with the recommendation below.

Parent materials live under `/Users/ethankwan/Desktop/INFO 376/` (siblings of `info376/`).

## Executive recommendation (Dec 8 practical)

| Piece | Approach | Why |
|-------|----------|-----|
| BM25 baseline | Use **`rank-bm25`** (already in `requirements.txt`) | Same Okapi-style BM25 family as Lec05 / Assignment 2; no Java/PyTerrier setup; fits Streamlit deadline |
| Show course knowledge | Implement **P@5, AP, MAP** ourselves from Lec09 formulas; document BM25 `k1`/`b` intuition from A2/Lec05 | Metrics are small, transparent, and central to the report |
| Preprocessing | Adapt course cleaning ideas to **ingredients** via `common.normalization` (not full NLTK/PyTerrier pipelines) | Recipes are short ingredient lists, not web prose |
| Ingredient-aware ranker | Custom score (coverage − missing); optional linear blend idea inspired by A1/A3 hybrids | Matches research question; keeps custom method clearly ours |
| Avoid for MVP | PyTerrier/Terrier indexes, PageRank, MovieLens CF/MF, copying A2 toy qrels | Heavy deps, off-topic, or circular evaluation |

**Do not** treat Assignment 1 “Best Match” (raw TF sum) as BM25. Course review notes explicitly warn against that mix-up.

---

## Relevant materials by assignment / notebook

### Lecture 02 activity — tiny search system

**Paths:** `../INFO376_Lec02_Activity/activity.ipynb`, `README.md`, `helpers.py`

**Concepts:** regex tokenization; naive full scan vs inverted index; Boolean AND on postings; TF / DF / IDF; TF-IDF score = Σ tf·idf over unique query terms; rank by score.

**Formulas (activity README):**
```text
tf(t,d) = raw count
df(t)   = docs containing t (full corpus)
idf(t)  = ln(N / df(t))
score   = sum(tf(t,d) * idf(t) for unique query terms)
```

**Adapt to PantrySearch:** Mental model for indexing/retrieval; simple tokenization mindset. Less useful as literal TF-IDF baseline (we already chose BM25). Ingredient matching is closer to set overlap than long-document TF-IDF.

---

### Lecture 05 — semantic / lexical search (HTML lab)

**Path:** `../INFO376_Lec05_Semantic_Search.html`  
**Also summarized in:** `../INFO376_InClass_Activities_Midterm_Review.md` (Topic 9 BM25)

**Concepts:** bag-of-words vectors; TF-IDF vs cosine; query likelihood; **BM25** with saturation and length normalization.

**BM25 (Lec05 / midterm review):**
```text
IDF(t) = ln(1 + (N - df + 0.5)/(df + 0.5))
tf_part = [tf·(k1+1)] / [tf + k1·(1 - b + b·|d|/avgdl)]
BM25(q,d) = Σ IDF(t)·tf_part(t,d)
Typical lab defaults: k1=1.2, b=0.75
```

**Adapt:** Primary conceptual source for our BM25 baseline. When using `rank-bm25`, cite these parameters/intuition in the report even if the library computes the sum.

---

### Assignment 1 — Best Match + PageRank hybrid

**Paths:**
- Instructions: `../Assignment 1/Assignment1 (Best Match & Page Rank) - Instructions.docx`
- `01_data_analysis.ipynb` — citation graph EDA
- `02_indexing.ipynb` — NLTK tokenize/stopwords/Porter stem; inverted index; **PyTerrier** index
- `03_PageRank.ipynb` — authority ranking
- `04_Final_HybridRanking.ipynb` — Best Match (sum of raw TFs from postings) + PageRank; `FinalScore = α·BestMatch + (1−α)·PageRank`

**Libraries:** NLTK, NetworkX, PyTerrier (Java)

**Adapt:**
- Preprocessing discipline: same cleaning for query and documents
- Hybrid **α-blend** as a reporting analogy for combining signals (content vs another score)—not PageRank on recipes
- Inverted-index intuition

**Do not adapt as-is:** PageRank (no citation graph); A1 “Best Match” raw TF sum as the BM25 baseline; requiring PyTerrier for the final app.

**Restriction note (A1 GenAI policy):** For that assignment, GenAI could help with syntax but not supply full function logic/copy-paste blocks. That policy governed Assignment 1 submissions; for the final project, still implement/understand our code and avoid dumping assignment notebooks into the repo.

---

### Assignment 2 — OpenWebText indexing + TF-IDF vs BM25 evaluation

**Paths:**
- `../Assignment 2/01_exploration.ipynb` — length skew → motivates BM25 length norm; sklearn TF-IDF exploration
- `../Assignment 2/02_indexing.ipynb` — `clean_text()` (lower, alpha tokens ≥3, stopwords, Porter stem); PyTerrier index; DF/TF inspection
- `../Assignment 2/03_evaluation.ipynb` — PyTerrier `TF_IDF` vs `BM25`; P@5, R@5, nDCG@5; **toy qrels = BM25 top-10 labeled relevant**
- `../Assignment 2/requirements.txt` — pandas, nltk, scikit-learn, **python-terrier**, etc.

**BM25 parameters (from student answers / notebook challenges):** `k1` = TF saturation; `b` = length normalization vs `avgdl`.

**Critical evaluation lesson:** BM25-derived toy qrels make TF-IDF vs BM25 comparisons **circular** (both looked perfect). PantrySearch already decided **human judgments** for P@5/MAP@10 (D16)—this assignment is the cautionary tale.

**Adapt:**
- Evaluation experiment structure: fixed corpus, queries, qrels; compare two rankers
- Precision@k usage; discuss why MAP/AP matter for multi-relevant pantry queries
- Preprocessing trade-offs narrative for the report
- Optional: keep stemming/stopwords **out** of ingredient MVP unless Andrew finds them helpful (ingredients ≠ web prose; over-stemming can hurt food terms)

**Avoid:** Reintroducing PyTerrier + Java for the course project app; reusing circular auto-labels.

---

### Assignment 3 — Movie recommender (content + collaborative + hybrid)

**Paths:** `../INFO376_Coding_Assignment3/INFO376_Assignment3.ipynb`, `README.txt`, `Assignment_Instructions.pdf`, `a3_support.py`

**Concepts:** user history; `rank_unseen`; content profiles; collaborative filtering; score normalization; hybrid `h = α·content + (1−α)·collab`.

**Libraries:** numpy, pandas, matplotlib (no BM25).

**Adapt:** Ranking/exclusion patterns; hybrid weighting language for report; “liked set” thinking is loosely related to pantry-as-positive-evidence—but recipes are retrieval, not MovieLens CF.

**Low priority for PantrySearch implementation.** Do not pull MovieLens code into the recipe search engine.

---

### Assignment 4 — User-KNN, Item-KNN, matrix factorization

**Paths:** `../INFO376_Assignment4/INFO376_A4_01_UserKNN.ipynb`, `..._02_ItemKNN...`, `..._03_MatrixFactorization...`, `START_HERE.md`

**Concepts:** neighborhood methods; RMSE; **coverage** = fraction of cases with a prediction (recommender sense—not ingredient coverage).

**Adapt carefully:** Vocabulary collision—“coverage” in A4 ≠ PantrySearch ingredient coverage. Optional related-work mention only. **Do not** implement KNN/MF for the Dec 8 MVP.

---

### Course review notes (formulas to reuse)

**Paths:**
- `../INFO376_Final_Exam_Review.md` — Lec09 metrics: P@k, R@k, F1, RR/MRR, **AP/MAP**, nDCG; A2 circular-eval warning
- `../INFO376_InClass_Activities_Midterm_Review.md` — tokenization variants; inverted index; TF-IDF; BM25 worked example

**MAP/AP (Lec09 style):**
```text
AP  = (1/R) Σ_k P(k)·rel(k)    # R = # relevant for the query
MAP = mean AP over queries
Precision@k = (# relevant in top k) / k
```

Implemented in `evaluation/metrics.py`. PantrySearch convention (D25): for final human eval, **`R` is pooled** from the dual-system judgment sheet (unique recipes labeled relevant for that query), not only relevants a single system returned. P@k still divides by `k` when fewer than `k` results exist.

---

## Technique → PantrySearch mapping

| Course technique | Use in PantrySearch? | How |
|------------------|----------------------|-----|
| Tokenization / normalization | Yes | `common.normalization` for ingredients; keep query/doc rules identical |
| Stopwords / stemming | Optional / limited | More useful for free text (deferred); risky for food names |
| Inverted index | Conceptual / optional | `rank-bm25` builds its own structures; no need for hand-rolled postings in MVP |
| TF-IDF | Optional secondary baseline | Not required if BM25 is the lexical baseline |
| BM25 | **Yes — primary baseline** | Prefer `rank-bm25`; explain with Lec05/A2 formulas |
| A1 Best Match (raw TF) | No as baseline | Too weak; easy to confuse with BM25 in the writeup |
| PageRank / citation hybrid | No | No recipe citation graph |
| P@k, AP, MAP | **Yes** | Implement from course formulas; human qrels |
| nDCG / Recall | Optional extras | Nice if time; not in current primary metric list |
| A2 toy auto-qrels | **No** | Conflicts with D16 human judgments |
| CF / MF / User-KNN | No for MVP | Different problem setting |
| Hybrid α weighting | Inspiration | Ingredient-aware score / possible score fusion later |

---

## BM25: course approach vs `rank-bm25`

| | Course style (PyTerrier / manual) | `rank-bm25` library |
|--|-----------------------------------|---------------------|
| What we did in class | A2: Terrier BM25 via PyTerrier; Lec05: formula walkthrough; A1 Best Match ≠ BM25 | Pure-Python Okapi BM25 helpers |
| Pros | Closest to Assignment 2 tooling; rich IR experiment API | Lightweight; already listed in project deps; no Java; easy in Streamlit |
| Cons | Java 17 + Terrier downloads; heavier teammate setup; overkill for ingredient docs | Must still explain parameters and corpus tokenization ourselves |
| Deadline fit | Risky for Dec 8 multi-machine demos | **Better** |

**Recommendation:** Implement the baseline with **`rank-bm25`**, tokenize pantry/recipe ingredient strings consistently, and in the report/presentation:
1. Write the Lec05 BM25 formula and role of `k1` / `b`
2. State that Assignment 2 used Terrier BM25 for the same family of ranking
3. Contrast custom ingredient-aware ranking against this lexical baseline
4. Implement evaluation metrics by hand to demonstrate course IR evaluation knowledge

If Ethan wants a stronger “from scratch” signal and time allows: a short notebook or doc cell deriving BM25 on the 8 sample recipes is enough—do not rebuild PyTerrier.

---

## Assignment-specific restrictions / pitfalls

1. **Do not copy** course notebooks, helper modules (`a3_support.py`, `a4_support.py`, Lec02 `helpers.py`), or datasets into `info376/`.
2. **A1 GenAI policy** applied to that assignment’s submissions (no pasting full function logic from assistants). Final project should still be understood/owned by the team.
3. **PyTerrier/Java** was required for A1/A2 environments—not a requirement for PantrySearch; adding it now is a setup risk.
4. **Naming collisions:** A4 “coverage” ≠ ingredient coverage; A1 “Best Match” ≠ BM25.
5. **Circular evaluation:** A2’s BM25-top-10 qrels must not be reused as a labeling strategy (already rejected in D16).
6. Course HTML/PDF exports and Canvas zips are submission artifacts only—not project dependencies.

---

## Suggested report talking points

- Pipeline learned in class: preprocess → index/retrieve → rank → evaluate with qrels  
- Why BM25 beats raw TF overlap for variable-length documents (even short recipes benefit from clear IDF/saturation story)  
- Why pantry search needs a second ranking signal (coverage / missing ingredients) beyond bag-of-words  
- Why human judgments + held-out test queries matter (A2 lesson + D16/D17)

---

## Follow-ups for teammates

- **Ethan:** wire `rank-bm25`; implement P@5/AP/MAP; keep sample corpus working first  
- **Andrew:** align Food.com cleaning with `common.normalization`; don’t assume NLTK stemming is required  
- **Momo:** UI can treat BM25 vs ingredient-aware as two methods; no PyTerrier  
- **Issy:** cite Lec05 BM25 + Lec09 MAP; mention A2 circular-eval caution when describing methodology
