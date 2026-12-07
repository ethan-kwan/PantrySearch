# How to complete PantrySearch relevance judgments

**Audience:** Ethan, Andrew, Momo, Issy  
**Sheet:** your assigned `judgments_dev_<name>.csv` (from `evaluation/output/assignments/`)  
**Rubric:** `evaluation/RUBRIC.md`  
**Time box:** aim for careful binary labels; skip inventing answers.

## What you are doing

For each row, decide whether the recipe is a **useful search result** for the listed pantry (binary `1` / `0`). Sheets are **blind**: you will not see BM25 vs ingredient-aware or any weight setting.

We are labeling the **development** pool first so Ethan can choose ingredient-aware weights. **Held-out test rankings are not exported yet** — do not ask for test labels until weights are fixed.

## Before you start

1. Read `evaluation/RUBRIC.md` once (2–3 minutes).
2. Open your CSV in Excel, Google Sheets, or Numbers.
3. Put your name (or first name) in the `judge` column for every row you label.

## For each row

Look at, in order:

1. `scenario` — what the cook is trying to make  
2. `query_ingredients` — the pantry they typed  
3. `recipe_name`  
4. `recipe_ingredients` — what the recipe requires  
5. `minutes` / `tags` — rough practicality  
6. `instructions_preview` — enough context to spot junk / mismatch hits  

Then set:

| Column | What to enter |
|--------|----------------|
| `relevant` | `1` = useful/relevant result, `0` = not |
| `judge` | your name |
| `notes` | optional; only if something is ambiguous |

### Do

- Follow the rubric (usefulness + pantry fit + practicality).
- Assume ordinary staples (salt, pepper, oil, water, etc.) are available.
- Mark degenerate hits (e.g. “how to prepare garlic” for a full dinner pantry) as `0`.

### Do not

- Use a fixed coverage % rule (e.g. “≥70% = relevant”).
- Leave `relevant` blank if you read the row — pick `1` or `0`.
- Change recipe text, reorder rows, or delete columns.
- Peek at `judgments_dev_meta.json` (analyst-only; reveals algorithms).
- Label **test** queries yet.

## Overlap rows

Everyone’s file includes the **same ~40 overlap rows**. Label those too. We use them to check agreement; majority vote resolves conflicts later.

## When you finish

1. Save as CSV (UTF-8 if asked).
2. Send your file back to Ethan (same filename is fine).
3. Ethan runs `combine_judgments.py`, then scores **dev** only to pick weights.

## Rough workload

See the assignment manifest after export. Expect on the order of **~70–110 rows per person** (exclusive share + overlap), depending on pool dedupe size.
