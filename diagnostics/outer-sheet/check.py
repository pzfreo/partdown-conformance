"""Run the nine frozen round 39 or 48 files with the diagnostic reader only."""
import csv
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT/"target/outer-sheet"
BASE = ROOT/"observed/families/coverage"
sys.path.insert(0, str(ROOT/"suite"))
import run


def main():
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--round", choices=["39","48"], default="39")
    number = cli.parse_args().round
    pilot = BASE/("round"+number)
    with (pilot/"outcomes.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 9
    if number == "48":
        assert sum(r["outcome"]=="fail" for r in rows)==6
    else:
        assert all("ambiguous STEP point" in r["reason"] for r in rows)
    ids = sorted(r["id"] for r in rows)
    env = dict(os.environ, PARTDOWN_SUITE_MODE="replay", PARTDOWN_CASES=str(pilot/"cases"),
               PARTDOWN_TIMEOUT="60")
    for key in ("PARTDOWN_OCCT_POINTS", "UPPART_POINT_EDGES"):
        if env.get(key):
            raise ValueError("need native settings")
    run.ADAPTER = HERE/"build/release/partdown-original"
    driver = json.dumps([str(run.ADAPTER.with_name("uppart-driver"))])
    results = run.batch(ids, env, driver, "3.1.1", HERE)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["id", "diagnostic_only", "result", "reason"])
    for i in ids:
        writer.writerow([i, *results[i]])


if __name__ == "__main__":
    main()
