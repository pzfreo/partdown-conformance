"""Audit unmodified cohort reports, retaining every ID with no completed report."""

import argparse
import csv
import gzip
import json
from pathlib import Path
from collections import Counter

from judge import groups, verify


def verify_builds(index, rows):
    expected = {(case["id"], path) for case in index for path in case["files"]}
    counts = Counter()
    for row in rows:
        key = row["id"], row["program"]
        if key not in expected:
            raise ValueError(f"unknown or duplicate program {key}")
        expected.remove(key)
        status = row["status"]
        if status not in ("built", "build", "error"):
            raise ValueError(f"unknown build status {status}")
        if status == "built" and row["diagnostic"]:
            raise ValueError(f"diagnostic on successful build {key}")
        counts[status] += 1
    if expected:
        raise ValueError(f"missing {len(expected)} program results")
    return counts


def summarize(inputs, reports, output):
    index = json.loads((inputs / "index.json").read_text())
    with gzip.open(reports / "builds.csv.gz", "rt", newline="") as f:
        print(verify_builds(index, csv.DictReader(f)))
    selected = groups(index)
    if set(p.name.removesuffix(".json.gz") for p in reports.glob("*.json.gz")) - set(
        selected
    ):
        raise ValueError("unrecognized cohort")
    outcomes = []
    issues = []
    for cohort, ids in selected.items():
        path = reports / f"{cohort}.json.gz"
        if path.exists():
            with gzip.open(path, "rt") as f:
                report = json.load(f)
            # Preserve the exact archived kernel identity while applying the
            # same strict verification to current and pre-rename reports.
            published = Path(__file__).resolve().parent/"reports"/path.name
            if (report["kernel"]["name"] == "uppart-experimental"
                    and published.is_file() and path.read_bytes() == published.read_bytes()):
                report["kernel"]["name"] = "partup-experimental"
            rows = verify(report, ids)
            outcomes.extend((r["id"], cohort, r["outcome"], r["result"]) for r in rows)
            issues.extend(
                (r["id"], r["outcome"], r["why"])
                for r in rows
                if r["outcome"] != "pass"
            )
        else:
            outcomes.extend((key, cohort, "unscored", "") for key in ids)
    if len({r[0] for r in outcomes}) != len(outcomes) or len(outcomes) != 3150:
        raise ValueError("incomplete inventory")
    with (reports / "issues.csv").open(newline="") as f:
        published = list(csv.reader(f))
    if published != [["id", "outcome", "why"], *map(list, sorted(issues))]:
        raise ValueError("issue list differs from original verdicts")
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
