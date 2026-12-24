"""Cross-tabulate two complete sets of case outcomes."""

import argparse
from collections import Counter
import csv
from pathlib import Path

OUTCOMES = ("pass", "fail", "refused", "unsupported", "crash", "timeout", "excluded")


def read(path):
    rows = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            key = row["id"]
            if not key or key in rows or row["outcome"] not in OUTCOMES:
                raise ValueError(f"invalid or duplicate outcome for {key!r}")
            rows[key] = row["outcome"]
    if not rows:
        raise ValueError("no results")
    return rows


def compare(a, b):
    left, right = read(a), read(b)
    pairs = {
        k: (left.get(k, "missing"), right.get(k, "missing"))
        for k in left.keys() | right.keys()
    }
    counts = Counter(pairs.values())
    labels = OUTCOMES if left.keys() == right.keys() else (*OUTCOMES, "missing")
    print(f"{'A / B':<12}", *(f"{v:>11}" for v in labels))
    for x in labels:
        print(f"{x:<12}", *(f"{counts[x, y]:11}" for y in labels))
    changed = sorted(k for k, (x, y) in pairs.items() if x != y)
    print(len(changed), "different IDs out of", len(pairs))
    for key in changed:
        print(key, *pairs[key], sep="\t")
    return bool(changed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a", type=Path)
    parser.add_argument("b", type=Path)
    raise SystemExit(compare(**vars(parser.parse_args())))
