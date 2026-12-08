# Quick judging guide (~15 minutes)

**Your file:** `evaluation/judgments/dev/assignments/judgments_dev_<yourname>.csv`  
**Rubric (30 sec):** `evaluation/RUBRIC.md`

## What to do

1. Open your CSV in Sheets / Excel.
2. For each row, read: **scenario → pantry → recipe name → ingredients → preview**.
3. Set **`relevant`** to `1` (useful result) or `0` (not useful).
4. Put your name in **`judge`**.
5. Save and send the CSV back to Ethan.

## Rules (keep it fast)

- Binary only. No coverage % cutoff.
- Staples (salt, pepper, oil, water) are OK to assume.
- Mark junk / mismatch hits (e.g. “how to peel garlic” for a dinner pantry) as `0`.
- Don’t open `judgments_dev_meta.json` (it reveals algorithms).
- Don’t label test queries yet.

## Workload

About **~30 rows** per person (exclusive share + a few shared overlap rows). Aim for **~15 minutes**.
