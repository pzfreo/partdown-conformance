"""Check complete native replay results against the live and historical runs."""

import csv
from pathlib import Path
import sys

from run import ROOT, inventory


def read(path, items):
    rows = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            key = row["id"]
            if key in rows or row["category"] != items[key]["category"]:
                raise ValueError(key)
            if items[key]["excluded"] and (row["outcome"], row["reason"]) != (
                "excluded",
                items[key]["excluded"],
            ):
                raise ValueError(key)
            rows[key] = (row["outcome"], row["result"])
    if rows.keys() != items.keys():
        raise ValueError(f"incomplete coverage in {path}")
    return rows


def verify(path):
    items = inventory(ROOT / "suite")
    old = read(ROOT / "observed/reports/outcomes.csv", items)
    live = read(ROOT / "results/combined/live/outcomes.csv", items)
    replay = read(path, items)
    for key, result in live.items():
        if old[key][0] == "pass" and result != old[key]:
            raise ValueError(f"lost historical pass or changed tier for {key}")
        if replay[key] != result:
            raise ValueError(f"{key} live {result}, replay {replay[key]}")
    print(len(items), "matching outcomes and results, all historical passes retained")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
