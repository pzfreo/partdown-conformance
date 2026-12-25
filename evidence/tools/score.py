"""Score every program once using the pinned checker's check(), keeping tracks separate."""

import argparse
import csv
import gzip
import json
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

from check_partdown_cases import check


def score(programs, output, compiler, verifier, jobs):
    output.mkdir(exist_ok=False, parents=True)
    with (programs / "ledger.csv").open() as f:
        ledger = list(csv.DictReader(f))
    index = {(r["collection"], r["program"]): r for r in ledger}
    assert len(index) == len(ledger)
    summary = []
    for name in ("shared", "expanded"):
        base = programs / name
        m = json.loads((base / "manifest.json").read_text())
        original = {e["stem"]: e for e in m["entries"]}
        seen = set()
        for group in ("inferred", "observed"):
            cases = base / group
            entries = json.loads((cases / "manifest.json").read_text())["entries"]
            for e in entries:
                k = e["stem"]
                assert (
                    k not in seen
                    and e == original[k]
                    and index[name, k]["track"] == group
                )
                seen.add(k)

            def run(entry, cases=cases):
                with tempfile.TemporaryDirectory() as temp:
                    args = SimpleNamespace(
                        steps=Path(temp),
                        cases=cases,
                        compiler=compiler,
                        verifier=verifier,
                        build=True,
                    )
                    return check(entry, args)

            with ThreadPoolExecutor(jobs) as pool:
                results = list(pool.map(run, entries))
            counts = Counter(e["status"] for e in results)
            print(name, group, dict(counts), flush=True)
            for r in results:
                index[name, r["stem"]]["status"] = r["status"]
            with gzip.open(output / f"{name}-{group}.json.gz", "wt") as f:
                json.dump(dict(m, entries=results, counts=counts), f, allow_nan=False)
            summary.append(
                {
                    "collection": name,
                    "track": group,
                    "total": len(results),
                    "passed": counts["pass"],
                    "counts": counts,
                }
            )
        assert seen == original.keys()
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    for name, rows in [
        ("all-programs", ledger),
        ("unrewritten", [r for r in ledger if r["track"] == "inferred"]),
    ]:
        with (output / (name + ".csv")).open("w") as f:
            w = csv.DictWriter(f, list(ledger[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("programs", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--compiler", default="partup")
    p.add_argument("--verifier", default="partdown-measure")
    p.add_argument("--jobs", type=int, default=4)
    score(**vars(p.parse_args()))
