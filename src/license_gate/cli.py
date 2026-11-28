"""dataset-license-gate SOURCES.csv: decide which dataset sources may be used."""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from typing import List, Optional

from .policy import ALLOWED, BLOCKED, DEFAULT_POLICY, REVIEW, decide, load_policy


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="dataset-license-gate", description=__doc__)
    parser.add_argument("sources", help="CSV with at least 'name' and 'license' columns")
    parser.add_argument("--policy", help="JSON policy file (default: built-in permissive policy)")
    parser.add_argument("--out", help="write a report CSV with status, spdx and reason columns")
    parser.add_argument("--strict", action="store_true", help="also fail when anything needs review")
    args = parser.parse_args(argv)

    try:
        policy = load_policy(args.policy) if args.policy else DEFAULT_POLICY
        with open(args.sources, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            fields = reader.fieldnames or []
            if "name" not in fields or "license" not in fields:
                raise ValueError(f"{args.sources}: needs 'name' and 'license' columns")
            rows = list(reader)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    counts: Counter = Counter()
    report = []
    for row in rows:
        d = decide(row.get("license"), policy)
        counts[d.status] += 1
        report.append({**row, "status": d.status, "spdx": d.spdx or "", "reason": d.reason})
        print(f"{d.status.upper():<8} {row['name']:<28} {d.reason}")
    print(f"\n{counts[ALLOWED]} allowed, {counts[BLOCKED]} blocked, {counts[REVIEW]} need review")

    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(fields) + ["status", "spdx", "reason"])
            writer.writeheader()
            writer.writerows(report)

    if counts[BLOCKED] or (args.strict and counts[REVIEW]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
