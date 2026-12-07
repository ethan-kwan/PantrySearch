"""
Split a blind judgment CSV across teammates and optionally add overlap rows.

Default: 4 shards with a small shared overlap set for agreement checks.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path
from typing import Sequence

from evaluation.judgment_export import JUDGMENT_FIELDNAMES

DEFAULT_JUDGES = ("ethan", "andrew", "momo", "issy")


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_rows(path: Path, rows: Sequence[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=JUDGMENT_FIELDNAMES)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in JUDGMENT_FIELDNAMES})


def assign_shards(
    rows: list[dict[str, str]],
    *,
    judges: Sequence[str] = DEFAULT_JUDGES,
    overlap: int = 40,
    seed: int = 376,
) -> dict[str, object]:
    """
    Partition rows into per-judge exclusive sets plus a shared overlap sample.

    Each judge receives: their exclusive rows ∪ overlap rows.
    """
    if not rows:
        raise ValueError("No judgment rows to assign")
    if overlap < 0 or overlap > len(rows):
        raise ValueError("overlap must be between 0 and the number of rows")

    rng = random.Random(seed)
    shuffled = list(rows)
    rng.shuffle(shuffled)

    overlap_rows = shuffled[:overlap]
    remainder = shuffled[overlap:]
    shards: dict[str, list[dict[str, str]]] = {name: [] for name in judges}

    for index, row in enumerate(remainder):
        shards[judges[index % len(judges)]].append(row)

    overlap_ids = {row["judgment_id"] for row in overlap_rows}
    packages: dict[str, list[dict[str, str]]] = {}
    for name, exclusive in shards.items():
        combined = exclusive + overlap_rows
        # Stable order by judgment_id for nicer sheets
        combined.sort(key=lambda item: item["judgment_id"])
        packages[name] = combined

    return {
        "judges": list(judges),
        "total_rows": len(rows),
        "overlap": overlap,
        "overlap_judgment_ids": sorted(overlap_ids),
        "exclusive_counts": {name: len(shards[name]) for name in judges},
        "package_counts": {name: len(packages[name]) for name in judges},
        "packages": packages,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Split blind judgments into teammate packages."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("evaluation/output/judgments_dev_blind.csv"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("evaluation/output/assignments"),
    )
    parser.add_argument("--overlap", type=int, default=40)
    parser.add_argument("--seed", type=int, default=376)
    parser.add_argument(
        "--judges",
        nargs="+",
        default=list(DEFAULT_JUDGES),
        help="Teammate short names for shard files",
    )
    args = parser.parse_args()

    rows = read_rows(args.input)
    result = assign_shards(
        rows, judges=args.judges, overlap=args.overlap, seed=args.seed
    )
    packages = result.pop("packages")  # type: ignore[misc]
    out_dir = args.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    for name, package_rows in packages.items():  # type: ignore[union-attr]
        write_rows(out_dir / f"judgments_dev_{name}.csv", package_rows)

    manifest_path = out_dir / "assignment_manifest.json"
    manifest_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"Wrote packages under {out_dir}")


if __name__ == "__main__":
    main()
