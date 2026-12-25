"""Matched non-scoring trials of archived standalone programs with two readers."""
from collections import Counter
import argparse
import csv
import json
import os
from pathlib import Path
import sys
import tempfile

from check import HERE, ROOT, run

GROUPS = {
    "Offsets": [
        "offset-tori-past-the-hole-02186cb79c128848",
        "offset-tori-past-the-hole-2e50f3612cc3ddd8",
        "offset-past-holes-e6f7afc6cf60f80f",
    ],
    "Apples": [
        "lemons-and-apples-0874ded2127e8faa",
        "lemons-and-apples-095fa40569f1ca79",
        "lemons-and-apples-d4123836b4a720c0",
    ],
    "Turned blends": [
        "fillet-onto-an-earlier-round-turned-321cdf91dcaa3d74",
        "fillet-down-the-crease-wider-0b5d404494fde704",
        "fillet-down-the-crease-wider-479459c24ee00bac",
    ],
}


EXPANSION = {
    "Apples": ["lemons-and-apples-"+i for i in
               ("3fd3ed33d6682dbd", "d30e1c829f23e7f1", "d71cc1bdf50a7534", "e8979e4211212350")],
    "Polygon rims": ["fillet-corner-radius-equals-round-cd6248faba746ad2"],
}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--expand",action="store_true")
    expand = cli.parse_args().expand
    with (ROOT/"observed/families/coverage/cases.csv").open() as f:
        rows = {r["id"]: r for r in csv.DictReader(f)}
    groups = {i: name for name, ids in GROUPS.items() for i in ids}
    assert sorted(Counter(groups.values()).values()) == [3, 3, 3]
    if expand:
        for file, prefix in (("matched.csv","lemons-and-apples-"),
                             ("round39.csv","fillet-corner-radius-equals-round-")):
            with Path(__file__).with_name(file).open() as f:
                passed = {r["id"] for r in csv.DictReader(f) if r["id"].startswith(prefix)
                          and r["diagnostic_only"]=="pass"
                          and (r.get("diagnostic_result") or r.get("result"))=="1e-7"}
            assert len(passed)==3
        groups = {i: name for name, ids in EXPANSION.items() for i in ids}
        assert len(groups)==5
    for key in ("PARTDOWN_OCCT_POINTS", "PARTUP_POINT_EDGES"):
        if os.getenv(key):
            raise ValueError("need native settings")
    pinned = run.ADAPTER
    driver = json.dumps([str(pinned.with_name("partup-driver"))])
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        for i in groups:
            row = rows[i]
            assert (row["isolated"] or row["combined"]) == "fail"
            src = ROOT/row["isolated_index"] if row["isolated_index"] else ROOT/"suite/cases"/i/"index.json"
            assert json.loads(src.read_text())["case"] == i
            (Path(tmp)/i).symlink_to(src.parent, target_is_directory=True)
        env = dict(os.environ, PARTDOWN_SUITE_MODE="replay", PARTDOWN_CASES=tmp, PARTDOWN_TIMEOUT="60")
        def measure(adapter):
            run.ADAPTER = adapter
            try:
                return run.batch(sorted(groups), env, driver, "3.1.1", HERE)
            finally:
                run.ADAPTER = pinned

        baseline = measure(pinned)
        diagnostic = measure(HERE/"build/release/partdown-original")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["family","id","pinned","pinned_result","pinned_reason",
                     "diagnostic_only","diagnostic_result","diagnostic_reason"])
    for i, name in groups.items():
        writer.writerow([name,i,*baseline[i],*diagnostic[i]])


if __name__ == "__main__":
    main()
