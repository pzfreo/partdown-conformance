"""After sampling every family, run only unseen cases in families with 3/3 passes."""

import csv
import json
import os
import sys
from pathlib import Path
import subprocess
from collections import Counter
from trial import HERE, ROOT


def selection(results):
    with (HERE / "inventory.csv").open() as f:
        rows = list(csv.DictReader(f))
    with results.open() as f:
        samples = list(csv.DictReader(f))
    if sorted((r["family"], r["id"]) for r in samples) != sorted(
        (r["family"], r["id"]) for r in rows if r["sample"]
    ):
        raise ValueError("complete the family pilot first")
    raw = json.loads(results.with_name("models.json").read_text())
    strict = {
        c["id"]
        for c in raw["cases"]
        if c["outcome"] == "pass" and c["result"] == "1e-7"
    }
    passed = Counter(
        r["family"] for r in samples if r["trial"] == "pass" and r["id"] in strict
    )
    return {
        r["id"]: r["family"]
        for r in rows
        if not r["sample"]
        and r["baseline"] == "unsupported"
        and passed[r["family"]] == 3
    }


if __name__ == "__main__":
    if not __debug__ or any(
        os.getenv(key) == "1" for key in ("PARTDOWN_OCCT_POINTS", "PARTUP_POINT_EDGES")
    ):
        raise ValueError("use the native compiler with validation enabled")
    ids = selection(Path(sys.argv[1]))
    dest = Path(sys.argv[2]).resolve()
    dest.mkdir()
    inputs = dest / "inputs"
    inputs.mkdir()
    path = dest / "holdout.ids"
    path.write_text("".join(i + "\n" for i in sorted(ids)))
    report = dest / "holdout.json"
    subprocess.run(
        [
            ROOT / "original/target/release/partdown-original",
            ROOT.parent / "partup/target/release/partup",
            path,
            "4",
            report,
        ],
        check=True,
        cwd=ROOT,
        env=dict(
            os.environ, PARTDOWN_OBSERVED_SOURCES=str(inputs), PARTDOWN_FAMILY_PILOT="1"
        ),
    )
    raw = json.loads(report.read_text())
    if (
        sorted(c["id"] for c in raw["cases"]) != sorted(ids)
        or raw["tolerance"] != 1e-7
        or raw["kernel"]["name"] != "partdown-observed"
    ):
        raise ValueError("unexpected holdout run")
    print(Counter((ids[c["id"]], c["outcome"]) for c in raw["cases"]))
