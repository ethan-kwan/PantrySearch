# Judgment packages

Blank (unlabeled) development sheets for human relevance labeling.

| Path | Purpose |
|------|---------|
| `dev/judgments_dev_blind.csv` | Full blind pool (200 rows) — do not peek at meta while judging |
| `dev/judgments_dev_meta.json` | Analyst-only algorithm/weight provenance |
| `dev/judgments_dev_summary.json` | Pool sizes and system list |
| `dev/assignments/judgments_dev_*.csv` | Per-teammate shards (80 rows each = 40 exclusive + 40 overlap) |
| `dev/assignments/assignment_manifest.json` | Overlap IDs and counts |

**Do not commit filled labels with real names into git unless the team agrees.** Prefer returning filled CSVs to Ethan for `combine_judgments.py`.

Held-out **test** rankings are intentionally not exported until IA weights are finalized on dev.
