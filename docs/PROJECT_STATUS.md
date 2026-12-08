# Project status — PantrySearch

Last updated: 2026-12-07 (finalized development-only evaluation for Dec 8)

## Summary

PantrySearch is presentation-ready with Food.com (~231k recipes), PantryPal UI, BM25 + ingredient-aware ranking, and **development-only** human evaluation. Held-out **test** evaluation was not completed (time). Final IA weights retained: `coverage_weight=1.0`, `missing_penalty=0.15`.

## Development results (NOT test)

| Method | P@5 | MAP@10 | Avg coverage | Avg missing |
|--------|----:|-------:|-------------:|------------:|
| BM25 | **0.640** | **0.634** | 0.585 | 3.24 |
| Ingredient-aware (mp=0.15) | 0.080 | 0.021 | 1.000 | 0.00 |

Package: `evaluation/results/dev/` (metrics JSON, labeled judgments, presentation charts).

IA penalties `{0.05, 0.15, 0.30}` **tied** on human P@5/MAP@10 (coverage-dominated trivial hits).

## What’s in the repo

- Ranking + `search()` + PantryPal (Food.com / sample toggle)
- Andrew preprocessing + expanded aliases
- Evaluation metrics, blind export, combine/score tooling
- 5 dev / 10 test query files (test rankings not exported)
- Completed **dev** labels + charts for the talk

## Not done

- Held-out test judgment export / scoring
- Hybrid BM25+IA ranking (ideas documented only)
- Algorithm changes after eval (frozen for presentation)
