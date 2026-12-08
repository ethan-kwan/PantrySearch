"""
Combine filled teammate judgment CSVs into one labeled sheet.

Rules:
- Exclusive rows: take the single filled label.
- Overlap rows: majority vote; ties → leave blank for adjudication (or --prefer).
- Does not invent labels for still-empty cells.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Optional

from evaluation.judgment_export import JUDGMENT_FIELDNAMES
from evaluation.score_judgments import parse_relevance


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=JUDGMENT_FIELDNAMES)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in JUDGMENT_FIELDNAMES})


def combine(
    shard_paths: list[Path],
    *,
    master_template: Optional[Path] = None,
) -> tuple[list[dict[str, str]], dict]:
    """
    Merge shards. If ``master_template`` is given, preserve its row order /
    recipe fields and only fill ``relevant`` / ``judge`` / ``notes``.
    """
    votes: dict[str, list[tuple[int, str, str]]] = defaultdict(list)
    templates: dict[str, dict[str, str]] = {}

    for path in shard_paths:
        for row in read_rows(path):
            jid = row["judgment_id"]
            templates.setdefault(jid, row)
            parsed = parse_relevance(row.get("relevant", ""))
            if parsed is None:
                continue
            judge = (row.get("judge") or path.stem).strip()
            notes = (row.get("notes") or "").strip()
            votes[jid].append((parsed, judge, notes))

    if master_template is not None:
        ordered = read_rows(master_template)
    else:
        ordered = [templates[jid] for jid in sorted(templates)]

    agreement = {"agreed": 0, "disagreed": 0, "single": 0, "unlabeled": 0, "ties": 0}
    combined: list[dict[str, str]] = []

    for row in ordered:
        jid = row["judgment_id"]
        out = dict(row)
        ballots = votes.get(jid, [])
        if not ballots:
            out["relevant"] = ""
            out["judge"] = ""
            agreement["unlabeled"] += 1
            combined.append(out)
            continue

        if len(ballots) == 1:
            label, judge, notes = ballots[0]
            out["relevant"] = str(label)
            out["judge"] = judge
            if notes:
                out["notes"] = notes
            agreement["single"] += 1
            combined.append(out)
            continue

        counts = Counter(label for label, _judge, _notes in ballots)
        top = counts.most_common()
        judges = "+".join(sorted({j for _l, j, _n in ballots}))
        if len(top) > 1 and top[0][1] == top[1][1]:
            out["relevant"] = ""
            out["judge"] = judges
            out["notes"] = "TIE — needs adjudication"
            agreement["ties"] += 1
            agreement["disagreed"] += 1
        else:
            out["relevant"] = str(top[0][0])
            out["judge"] = judges
            if len(counts) == 1:
                agreement["agreed"] += 1
            else:
                agreement["disagreed"] += 1
                note = "majority over disagreement"
                out["notes"] = (
                    f"{out['notes']} | {note}" if out.get("notes") else note
                )
        combined.append(out)

    return combined, agreement


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Combine filled teammate judgment CSVs."
    )
    parser.add_argument(
        "shards",
        nargs="+",
        type=Path,
        help="Filled teammate CSV paths",
    )
    parser.add_argument(
        "--master",
        type=Path,
        default=Path("evaluation/output/judgments_dev_blind.csv"),
        help="Original blind sheet (row order / recipe fields)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("evaluation/output/judgments_dev_labeled.csv"),
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("evaluation/output/judgments_dev_combine_report.json"),
    )
    args = parser.parse_args()

    rows, agreement = combine(args.shards, master_template=args.master)
    write_rows(args.output, rows)
    report = {
        "shard_count": len(args.shards),
        "row_count": len(rows),
        "labeled": sum(1 for row in rows if row.get("relevant") in {"0", "1"}),
        "agreement": agreement,
        "output": str(args.output),
    }
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
