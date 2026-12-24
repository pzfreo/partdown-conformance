"""Run the pinned upstream judge by cohort. Invoke from the repository root."""

import argparse
from collections import Counter, defaultdict
import csv
import json
import os
from pathlib import Path
import subprocess


def groups(rows):
    result = defaultdict(list)
    for r in rows:
        group = r["kind"]
        if group == "operation":
            group = r["category"]
        if r["id"].startswith("step-nist-"):
            group = "nist"
        if group == "gap":
            raise ValueError(r["id"])
        result[group].append(r["id"])
    return result


def verify(report, ids):
    if (
        report["suite"],
        report["contract"],
        report["tolerance"],
        report["kernel"]["name"],
    ) != ("3.1.1", "3.1.1", 1e-7, "uppart-experimental"):
        raise ValueError("wrong judge, tolerance or adapter")
    cases = report["cases"]
    if sorted(c["id"] for c in cases) != sorted(ids):
        raise ValueError("incomplete or duplicate cases")
    if any(
        c["outcome"] not in ("pass", "refused", "fail", "unsupported", "crash")
        for c in cases
    ):
        raise ValueError("unexpected verdict")
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--compiler", required=True)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument(
        "--adapter", default="original/target/release/partdown-original"
    )
    args = parser.parse_args()
    if os.environ.get("PARTDOWN_OCCT_POINTS") == "1":
        raise ValueError("native runs only")
    rows = json.loads((args.inputs / "index.json").read_text())
    selected = groups(rows)
    invalid = set(Path("original/unmapped-invalid.ids").read_text().splitlines())
    if set(selected["rejection"]) != invalid:
        raise ValueError("wrong rejection partition")
    args.output.mkdir()
    with (args.output / "outcomes.csv").open("x") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["id", "cohort", "outcome", "result"])
        for name in sorted(
            selected,
            key=lambda k: (k != "rejection", k != "query-input", len(selected[k])),
        ):
            ids = selected[name]
            print(name, len(ids), flush=True)
            path = args.output / (name + ".ids")
            path.write_text("".join(i + "\n" for i in ids))
            dest = path.with_suffix(".json")
            subprocess.run(
                [args.adapter, args.compiler, str(path), str(args.jobs), str(dest)],
                check=True,
            )
            cases = verify(json.loads(dest.read_text()), ids)
            for c in sorted(cases, key=lambda c: c["id"]):
                w.writerow([c["id"], name, c["outcome"], c["result"]])
            out.flush()
            print(Counter(c["outcome"] for c in cases), flush=True)


if __name__ == "__main__":
    main()
