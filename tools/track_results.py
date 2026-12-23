"""Check a rerun against a prior report by program and unchanged reference checks."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


def index(entries):
    result = {r["stem"]: r for r in entries}
    if not result or len(result) != len(entries):
        raise ValueError("missing or duplicate stems")
    return result


def compare(manifest, previous, current, changes):
    expected, old, new = [
        index(json.loads(path.read_text())["entries"])
        for path in (manifest, previous, current)
    ]
    if expected.keys() != old.keys() or expected.keys() != new.keys():
        raise ValueError("different programs")
    counts = Counter()
    rows = []
    for stem, ref in expected.items():
        before, after = old[stem], new[stem]
        for r in (before, after):
            if any(k not in r or r[k] != v for k, v in ref.items()):
                raise ValueError(f"reference changed for {stem}")
        a, b = before["status"], after["status"]
        if b == "pass":
            if ref.get("reject"):
                if after.get("exit_code") != 1 or not after.get("error"):
                    raise ValueError(f"missing rejection evidence for {stem}")
            elif "actual" not in after:
                raise ValueError(f"missing measurement for {stem}")
        counts[a, b] += 1
        if a != b or b != "pass":
            reason = after.get("error", "").partition(".part:")[-1]
            if not reason:
                reason = after.get("error", "")
            rows.append(
                [
                    stem,
                    ref["test"],
                    a,
                    b,
                    " ".join(reason.split()),
                    after.get("actual", {}).get("point_errors", ""),
                ]
            )
    with changes.open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["stem", "test", "previous", "current", "diagnostic", "point_errors"]
        )
        w.writerows(rows)
    for (a, b), total in sorted(counts.items()):
        print(f"{a} to {b} — {total}")
    return not any(a == "pass" and b != "pass" for a, b in counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("manifest", "previous", "current", "changes"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    raise SystemExit(0 if compare(**vars(args)) else 1)
