# Project status — PantrySearch

Last updated: 2026-12-07 (formal Food.com eval prep; main pushed)

Status reflects **actual repository contents**, not planned features.

## Summary

`main` is pushed with ranking, PantryPal UI, Andrew’s preprocessing, evaluation metrics/export/scorer, and **formal evaluation prep**: 10 dev + 30 held-out test queries, binary rubric, multi-weight **dev** blind sheet (200 rows), and 4 teammate assignment packages. **No artificial labels. No test export. No weight tuning on test.**

## What’s ready for the team

| Artifact | Location |
|----------|----------|
| Rubric | `evaluation/RUBRIC.md` |
| Judging instructions | `evaluation/JUDGING_GUIDE.md` |
| Dev queries (10) | `evaluation/queries/dev_queries.json` |
| Test queries (30, held out) | `evaluation/queries/test_queries.json` |
| Blind master CSV | `evaluation/judgments/dev/judgments_dev_blind.csv` |
| Per-person sheets | `evaluation/judgments/dev/assignments/judgments_dev_{ethan,andrew,momo,issy}.csv` |

## Judgment volume (dev)

- Systems pooled: BM25 + IA weights `(1.0, 0.05|0.15|0.30|0.50)`, top-10 each
- Deduped pool: **200** unique recipe–query pairs (20 per query × 10)
- Unique labels needed: **200**
- With 40-row overlap × 4 judges: **320** person-judgments total → **80 rows/person**

## Blocked until labels exist

1. Team fills assignment CSVs using the rubric  
2. `combine_judgments.py` → labeled master  
3. Score **dev** → choose IA weights  
4. Only then export test rankings (`--allow-test-export`) and label/score test  

## Latency / ranking notes (unchanged)

Full Food.com queries ~3–6 s; IA still favors short high-coverage recipes — human labels are the fix for evaluation claims.
