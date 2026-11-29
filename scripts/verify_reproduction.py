#!/usr/bin/env python3
"""Compare reproduced cross-task aggregate metrics with published results."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

METRICS = ("recall_at_5", "recall_at_10", "mrr")


def read_rows(path: Path) -> dict[tuple[str, str], dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    keyed = {(row["task_type"], row["method"]): row for row in rows}
    if len(rows) != 9 or len(keyed) != 9:
        raise ValueError(f"Expected nine unique task/method rows in {path}, found {len(rows)}")
    return keyed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", type=Path, required=True)
    parser.add_argument("--actual", type=Path, required=True)
    parser.add_argument("--tolerance", type=float, default=1e-12)
    args = parser.parse_args()

    expected = read_rows(args.expected)
    actual = read_rows(args.actual)
    if set(expected) != set(actual):
        raise ValueError("Expected and reproduced task/method keys differ")

    failures = []
    for key in sorted(expected):
        for metric in METRICS:
            expected_value = float(expected[key][metric])
            actual_value = float(actual[key][metric])
            difference = abs(expected_value - actual_value)
            if difference > args.tolerance:
                failures.append((key, metric, expected_value, actual_value, difference))

    if failures:
        for key, metric, expected_value, actual_value, difference in failures:
            print(
                f"MISMATCH {key[0]}/{key[1]} {metric}: "
                f"expected={expected_value:.16g} actual={actual_value:.16g} "
                f"difference={difference:.3g}"
            )
        raise SystemExit(1)

    print(
        f"Reproduction verified: all {len(expected) * len(METRICS)} aggregate "
        f"metrics match within tolerance {args.tolerance:g}."
    )


if __name__ == "__main__":
    main()
