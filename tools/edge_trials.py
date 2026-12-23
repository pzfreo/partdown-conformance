"""Compare the 965 preselected cases with and without UpPart point selection."""

import argparse
import csv
import json
import os
import subprocess
from collections import Counter
from pathlib import Path

from original import OUTCOMES, report

IDS = Path("original/edge-boolean.ids")
FOLLOWUP = Path("original/edge-followup.ids")


def compare(shared, trial, followup=False):
    expected = (FOLLOWUP if followup else IDS).read_text().splitlines()
    count = 32 if followup else 965
    if len(set(expected)) != count or len(expected) != count:
        raise ValueError("bad trial inventory")
    # Validate the original suite, tolerance and exact source ID groups.
    report(shared)
    with (shared / "cases.csv").open() as f:
        original = {c["id"]: c["outcome"] for c in csv.DictReader(f)}
    data = json.loads((trial / "extended.json").read_text())
    if (data["suite"], data["contract"], data["tolerance"], data["kernel"]["name"]) != (
        "3.1.1",
        "3.1.1",
        1e-7,
        "partdown-step-local",
    ):
        raise ValueError("incompatible trial")
    if sorted(c["id"] for c in data["cases"]) != sorted(expected):
        raise ValueError("missing, duplicate or unexpected trial ID")
    counts = Counter()
    with (trial / "comparison.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "shared", "point_selector_enabled", "result", "diagnostic"])
        for c in sorted(data["cases"], key=lambda c: c["id"]):
            before = original[c["id"]]
            after = c["outcome"]
            if before not in OUTCOMES or after not in OUTCOMES:
                raise ValueError(c["id"])
            counts[before, after] += 1
            reason = c.get("why") or next(
                (o["error"] for o in c.get("ops", []) if o.get("error")), ""
            )
            w.writerow([c["id"], before, after, c["result"], " ".join(reason.split())])
    print("Shared and extended verdicts", dict(counts))
    return sum(counts[k, "pass"] for k in OUTCOMES) == len(expected)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("shared", type=Path, help="complete original.py results directory")
    p.add_argument(
        "trial", type=Path, help="new directory for the separate extension run"
    )
    p.add_argument("--compiler", default="uppart")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--summarize", action="store_true")
    p.add_argument(
        "--followup",
        action="store_true",
        help="restrict to the 32 historical follow-up cases",
    )
    args = p.parse_args()
    if args.jobs < 1:
        p.error("jobs must be positive")
    if not args.summarize:
        args.trial.mkdir(parents=True, exist_ok=False)
        with (args.trial / "extended.log").open("w") as log:
            subprocess.run(
                [
                    "target/release/partdown-original",
                    args.compiler,
                    FOLLOWUP if args.followup else IDS,
                    str(args.jobs),
                    args.trial / "extended.json",
                ],
                check=True,
                stderr=log,
                env=dict(os.environ, UPPART_POINT_EDGES="1", RUST_MIN_STACK="33554432"),
            )
    return 0 if compare(args.shared, args.trial, args.followup) else 1


if __name__ == "__main__":
    raise SystemExit(main())
