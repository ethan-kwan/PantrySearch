# PantrySearch — Development evaluation (final)

**These are development-only results.** No held-out test evaluation was completed before the presentation deadline.

## Final IA weights

- `coverage_weight = 1.0`
- `missing_penalty = 0.15` (provisional default retained; see penalty-tie note)

## Human judgments

- 100 pooled blind labels over 5 development queries (top-10 BM25 ∪ IA weight candidates)
- Relevant / not: 31 / 69
- Labeled file: `evaluation/results/dev/judgments_dev_labeled.csv`

## Primary metrics (human relevance)

| Method | Precision@5 | MAP@10 |
|--------|------------:|-------:|
| BM25 | 0.640 | 0.634 |
| Ingredient-aware (mp=0.15) | 0.080 | 0.021 |

## Descriptive pantry-fit (secondary)

| Method | Avg coverage | Avg missing |
|--------|-------------:|------------:|
| BM25 | 0.585 | 3.240 |
| Ingredient-aware (mp=0.15) | 1.000 | 0.000 |

## Why all three penalty weights tied

On this 5-query / 100-label development pool, IA with missing_penalty in {0.05, 0.15, 0.30} produced identical Precision@5 and MAP@10. The coverage term dominates: all three settings retrieve near-perfect-coverage recipes (often trivial single-ingredient / prep items), so changing the missing penalty does not reorder the top ranks enough to change human metrics.

## Ranking examples (top-1)

- **dev_01** (Quick breakfast omelette / scramble)
  - BM25: passover cheese puff (cov=0.5, miss=3)
  - IA: galuska for stew dumplings (cov=1.0, miss=0)
- **dev_02** (Weeknight vegetarian pasta)
  - BM25: pasta wtih no cook tomato mozzarella sauce (cov=0.5714, miss=3)
  - IA: tomato paste (cov=1.0, miss=0)
- **dev_03** (Chicken and rice dinner)
  - BM25: chicken fried rice (cov=0.75, miss=2)
  - IA: julia child method of preparing garlic (cov=1.0, miss=0)
- **dev_04** (Taco / Tex-Mex night)
  - BM25: tortilla casserole oamc (cov=0.625, miss=3)
  - IA: tomato paste (cov=1.0, miss=0)
- **dev_05** (Vegetarian Asian stir-fry)
  - BM25: ginger noodles with tofu (cov=0.8, miss=2)
  - IA: crystallized ginger ginger syrup ginger sugar (cov=1.0, miss=0)

## Limitations

- Development-only evaluation (5 queries, 100 pooled labels); no held-out test export/scoring due to time.
- Exact whole-ingredient matching (chicken ≠ chicken breast) limits recall and pantry fit.
- Ingredient-aware score rewards coverage and can rank trivial high-coverage recipes above meal-like dishes.
- Human relevance ≠ pantry coverage; descriptive coverage/missing metrics are secondary.
- Issy’s exclusive rows were labeled by Ethan to complete the pool after Momo/Andrew/Ethan submissions.

## Potential hybrid improvements (future; not implemented)

- Blend signals: final = α·normalize(BM25) + (1-α)·IA_score (tune α on dev only).
- Add a minimum non-staple ingredient count / length prior so single-ingredient prep pages rank lower.
- Require overlap with ≥k distinct query pantry terms before IA ranking.
- Down-weight recipes whose matched set is only staples or a single shared aromatic (e.g. garlic).
- Optional post-filter: exclude results with coverage=1 but missing meal tags / very short ingredient lists.

## Charts

- `charts/presentation_precision_at_5.png`
- `charts/presentation_map_at_10.png`
- `charts/presentation_avg_coverage.png`
- `charts/presentation_avg_missing.png`
- `charts/presentation_penalty_tie.png`
