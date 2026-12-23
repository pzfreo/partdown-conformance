"""Score a second producer's exports against the manifest, alongside a prior run."""

import argparse
import csv
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from check_partdown_cases import check


def compare(args):
    entries = json.loads((args.cases / "manifest.json").read_text())["entries"]
    previous = json.loads(args.baseline.read_text())["entries"]
    by_stem = {e["stem"]: e for e in previous}
    if not entries or len(entries) != len(previous) or len(entries) != len(by_stem):
        raise ValueError("missing or duplicate baseline entries")
    for e in entries:
        stem = e["stem"]
        old = by_stem.get(stem)
        if (
            not stem
            or Path(stem).name != stem
            or not old
            or "status" not in old
            or any(k not in old or old[k] != v for k, v in e.items())
        ):
            raise ValueError(f"manifest and baseline differ at {stem!r}")
    if len({e["stem"] for e in entries}) != len(entries):
        raise ValueError("duplicate manifest stem")
    if not args.steps.is_dir() or not any(
        (args.steps / (s + ".step")).is_file() for s in by_stem
    ):
        raise ValueError("no matching STEP filenames in export directory")
    args.build = False
    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda e: check(e, args), entries))
    args.out.mkdir(parents=True, exist_ok=False)
    counts = Counter()
    with (args.out / "comparison.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "id",
                "stem",
                "baseline",
                "candidate",
                "baseline_volume",
                "candidate_volume",
                "baseline_area",
                "candidate_area",
            ]
        )
        for r in results:
            old = by_stem[r["stem"]]
            status = r["status"]
            if (
                not r.get("reject")
                and not (args.steps / (r["stem"] + ".step")).is_file()
            ):
                status = "missing"
                r["status"] = status
            counts[old["status"], status] += 1
            w.writerow(
                [
                    r["id"],
                    r["stem"],
                    old["status"],
                    status,
                    *[
                        x.get("actual", {}).get(k)
                        for k in ["volume", "area"]
                        for x in (old, r)
                    ],
                ]
            )
    (args.out / "candidate.json").write_text(
        json.dumps({"producer": args.producer, "entries": results}, allow_nan=False)
        + "\n"
    )
    for (baseline, candidate), count in sorted(counts.items()):
        print(f"Baseline {baseline}, candidate {candidate} — {count}")
    return all(r["status"] == "pass" for r in results)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("cases", "baseline", "steps", "out"):
        p.add_argument(name, type=Path)
    p.add_argument(
        "--producer", required=True, help="producer and version being tested"
    )
    p.add_argument("--verifier", default="target/release/partdown-measure")
    p.add_argument("--jobs", type=int, default=4)
    args = p.parse_args()
    if args.jobs < 1:
        p.error("jobs must be positive")
    return 0 if compare(args) else 1


if __name__ == "__main__":
    raise SystemExit(main())
