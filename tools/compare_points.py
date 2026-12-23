"""List Springcraft's two verdicts per case. Never combine them into a score."""

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path


def load(path, inventory, name, count):
    ids = Path("original", inventory).read_text().splitlines()
    data = json.loads(path.read_text())
    if (
        len(ids) != count
        or len(set(ids)) != count
        or sorted(c["id"] for c in data["cases"]) != sorted(ids)
        or data["suite"] != "3.1.1"
        or data["contract"] != "3.1.1"
        or data["tolerance"] != 1e-7
        or data["kernel"]["name"] != name
    ):
        raise ValueError(f"unexpected run or inventory for {path}")
    return {c["id"]: c for c in data["cases"]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("primary", type=Path)
    p.add_argument("diagnostic", type=Path)
    args = p.parse_args()
    baseline = load(args.primary, "edge-boolean.ids", "partdown-step-local", 965)
    trial = load(args.diagnostic, "edge-ambiguous.ids", "partdown-step-occt-points", 18)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        ["id", "primary", "occt_points", "checks_repeated", "remaining_errors"]
    )
    for key, after in sorted(trial.items()):
        before = baseline[key]
        if any(before[k] != after[k] for k in ("a", "b", "test", "family", "kind")):
            raise ValueError(f"changed inputs for {key}")
        checks = Counter(c["clause"] for c in before["checks"])
        repeated = Counter(c["clause"] for c in after["checks"])
        if checks - repeated:
            raise ValueError(f"checks missing for {key}")
        errors = [
            f"{c['clause']} {c['detail']}" for c in after["checks"] if not c["ok"]
        ]
        writer.writerow(
            [key, before["result"], after["result"], checks.total(), " | ".join(errors)]
        )


if __name__ == "__main__":
    main()
