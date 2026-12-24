"""Audit unmodified cohort reports, retaining every ID with no completed report."""

import argparse
import csv
import gzip
import json
from pathlib import Path
from collections import Counter

from judge import groups, verify


def summarize(inputs, reports, output):
    selected = groups(json.loads((inputs / "index.json").read_text()))
    if set(p.name.removesuffix(".json.gz") for p in reports.glob("*.json.gz")) - set(
        selected
    ):
        raise ValueError("unrecognized cohort")
    outcomes = []
    for cohort, ids in selected.items():
        path = reports / f"{cohort}.json.gz"
        if path.exists():
            with gzip.open(path, "rt") as f:
                rows = verify(json.load(f), ids)
            outcomes.extend((r["id"], cohort, r["outcome"], r["result"]) for r in rows)
        else:
            outcomes.extend((key, cohort, "unscored", "") for key in ids)
    if len({r[0] for r in outcomes}) != len(outcomes) or len(outcomes) != 3150:
        raise ValueError("incomplete inventory")
    with output.open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["id", "cohort", "outcome", "result"])
        writer.writerows(sorted(outcomes))
    print(Counter(r[2] for r in outcomes))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("inputs", "reports", "output"):
        p.add_argument(key, type=Path)
    summarize(**vars(p.parse_args()))
