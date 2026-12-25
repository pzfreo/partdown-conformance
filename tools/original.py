"""Run Springcraft's own judge and index its unmodified per-case results."""

import argparse
import csv
import json
import os
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

SMOKE = {"box-box-02fad487a9843fd9", "dips-past-axis-013117eb896de564"}
OUTCOMES = ["pass", "fail", "refused", "unsupported", "crash"]


def selection(smoke=False):
    with open("coverage.tsv") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if len(rows) != 5217 or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("unexpected or duplicate coverage IDs")
    invalid = set(Path("original/unmapped-invalid.ids").read_text().splitlines())
    groups = defaultdict(list)
    for r in rows:
        if r["programs"] and (not smoke or r["id"] in SMOKE):
            group = {"reject": "reject", "sequential-many": "patterns"}.get(
                r["programs"], "positive"
            )
            groups[group].append(r["id"])
        elif not smoke and r["category"] != "step" and r["id"] not in invalid:
            groups["additional"].append(r["id"])
    if sum(map(len, groups.values())) != (len(SMOKE) if smoke else 4848):
        raise ValueError("selection has changed")
    return rows, groups


def report(out, smoke=False):
    rows, groups = selection(smoke)
    by_id = {}
    for name, ids in groups.items():
        data = json.loads((out / f"{name}.json").read_text())
        if (
            data["suite"],
            data["contract"],
            data["tolerance"],
            data["kernel"]["name"],
        ) != ("3.1.1", "3.1.1", 1e-7, "partdown-step-local"):
            raise ValueError(f"incompatible {name} run")
        cases = data["cases"]
        if sorted(c["id"] for c in cases) != sorted(ids):
            raise ValueError(f"missing, duplicate or extra {name} case")
        by_id.update((c["id"], c) for c in cases)
    counts = defaultdict(Counter)
    cohorts = defaultdict(Counter)
    tiers = Counter()
    clauses = defaultdict(Counter)
    with (out / "cases.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "id",
                "category",
                "selection",
                "outcome",
                "result",
                "checks_run",
                "checks_failed",
                "checks_skipped",
                "reason",
            ]
        )
        for row in rows:
            key, category = row["id"], row["category"]
            if key not in by_id:
                if not smoke:
                    w.writerow(
                        [key, category, "", "excluded", "", 0, 0, 0, row["first_gap"]]
                    )
                    counts[category]["excluded"] += 1
                continue
            c = by_id[key]
            outcome = c["outcome"]
            if outcome not in OUTCOMES:
                raise ValueError(outcome)
            counts[category][outcome] += 1
            tiers[c["result"]] += 1
            cohort = "Existing collection" if row["programs"] else "Additional cases"
            cohorts[cohort][outcome] += 1
            checks = Counter()
            for check in c.get("checks", []):
                status = (
                    "skipped"
                    if not check.get("ran", True)
                    else ("ok" if check["ok"] else "failed")
                )
                checks[status] += 1
                clauses[check["clause"]][status] += 1
            w.writerow(
                [
                    key,
                    category,
                    cohort,
                    outcome,
                    c["result"],
                    checks["ok"] + checks["failed"],
                    checks["failed"],
                    checks["skipped"],
                    " ".join(
                        (
                            c.get("why")
                            or next(
                                (
                                    op["error"]
                                    for op in c.get("ops", [])
                                    if op.get("error")
                                ),
                                "",
                            )
                            or (
                                f"unavailable operation for {c['test']}"
                                if outcome == "unsupported"
                                else ""
                            )
                        ).split()
                    ),
                ]
            )
    totals = sum(counts.values(), Counter())
    columns = OUTCOMES + ["excluded"]
    lines = [
        "# Springcraft 3.1.1 · seed 1 · "
        + ("smoke test" if smoke else "PartUp via Partdown and STEP"),
        "",
        f"Springcraft judged {len(by_id):,} IDs. Its pass count includes required and allowed refusals. The result table separates those from numerical passes. A case can fail the strict tolerance and meet a looser one.",
        "",
        "| Category | Pass | Fail | Refused | Unsupported | Crash | Excluded |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for cat, values in sorted(counts.items()) + [("Total", totals)]:
        lines.append(
            "| " + cat + " | " + " | ".join(str(values[k]) for k in columns) + " |"
        )
    lines += [
        "",
        "| Selection | Pass | Fail | Refused | Unsupported | Crash |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for cohort, v in sorted(cohorts.items()):
        lines.append(
            "| " + cohort + " | " + " | ".join(str(v[k]) for k in OUTCOMES) + " |"
        )
    lines += ["", "| Springcraft result | IDs |", "|---|---:|"]
    lines += [f"| {k} | {v} |" for k, v in sorted(tiers.items())]
    lines += ["", "| Clause | Passed | Failed | Skipped |", "|---|---:|---:|---:|"]
    for clause, v in sorted(clauses.items()) + [
        ("Total", sum(clauses.values(), Counter()))
    ]:
        lines.append(f"| {clause} | {v['ok']} | {v['failed']} | {v['skipped']} |")
    (out / "results.md").write_text("\n".join(lines) + "\n")
    print(dict(totals), flush=True)
    return totals["pass"] == len(by_id)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--compiler", default="partup")
    parser.add_argument("--jobs", default=4, type=int)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument(
        "--summarize",
        action="store_true",
        help="rebuild the index from existing runner JSON",
    )
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("jobs must be positive")
    if not args.summarize:
        args.out.mkdir(parents=True, exist_ok=False)
        _, groups = selection(args.smoke)
        for name, ids in groups.items():
            selection_file = args.out / f"{name}.ids"
            selection_file.write_text("".join(x + "\n" for x in ids))
            with (args.out / f"{name}.log").open("w") as log:
                subprocess.run(
                    [
                        "target/release/partdown-original",
                        args.compiler,
                        selection_file,
                        str(args.jobs),
                        args.out / f"{name}.json",
                    ],
                    env=dict(
                        os.environ, RUST_MIN_STACK="33554432", PARTUP_POINT_EDGES="0"
                    ),
                    stderr=log,
                    check=True,
                )
    return 0 if report(args.out, args.smoke) else 1


if __name__ == "__main__":
    raise SystemExit(main())
