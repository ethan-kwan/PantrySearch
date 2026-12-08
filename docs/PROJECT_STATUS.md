# Project status — PantrySearch

Last updated: 2026-12-07 (reduced labeling load for Dec 8 presentation)

## Summary

Time-boxed human eval: **5 dev queries**, IA missing penalties `{0.05, 0.15, 0.30}`, top-10 pools, **100** blind rows, **31 rows/teammate** (~15 min). **10** held-out test queries are written but **not** exported until weights are finalized.

## Team labeling (do this first)

| Person | File | Rows |
|--------|------|------|
| Ethan / Andrew / Momo / Issy | `evaluation/judgments/dev/assignments/judgments_dev_<name>.csv` | 31 each |

Guide: `evaluation/JUDGING_GUIDE.md` · Rubric: `evaluation/RUBRIC.md`

## Integrity constraints

- Blind sheets (no algorithm/weight columns)
- Dev vs test separated; no test export yet
- Queries chosen for pantry/scenario diversity, not method performance
- No artificial labels; no weight tuning on test
