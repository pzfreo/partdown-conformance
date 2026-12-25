"""Run the original seed-1 judge with observed-syntax inputs only."""

import argparse
import csv
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def inventory():
    with (ROOT / "coverage.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    invalid = set((ROOT / "original/unmapped-invalid.ids").read_text().splitlines())
    invalid.update(r["id"] for r in rows if r["programs"] == "reject")
    categories = {r["id"]: r["category"] for r in rows}
    skipped = {key: "unverified rejection policy" for key in invalid}
    skipped.update(
        {key: "STEP fixture" for key, cat in categories.items() if cat == "step"}
    )
    if (
        len(categories) != 5217
        or len(rows) != 5217
        or len(invalid) != 249
        or len(skipped) != 428
        or not skipped.keys() <= categories.keys()
    ):
        raise ValueError("unexpected original selection")
    return categories, skipped


def run(output, compiler, adapter, jobs):
    categories, skipped = inventory()
    if os.getenv("PARTDOWN_FAMILY_PILOT") in ("1", "largest"):
        raise ValueError("use families/trial.py for pilot runs")
    if not __debug__ or any(
        os.environ.get(k) == "1" for k in ("PARTDOWN_OCCT_POINTS", "PARTUP_POINT_EDGES")
    ):
        raise ValueError("use native defaults and enable assertions")
    output = output.resolve()
    output.mkdir()
    files = output / "inputs"
    files.mkdir()
    ids = output / "selected.ids"
    ids.write_text(
        "".join(i + "\n" for i in sorted(categories.keys() - skipped.keys()))
    )
    subprocess.run(
        [adapter.resolve(), compiler.resolve(), ids, str(jobs), output / "judge.json"],
        check=True,
        cwd=ROOT,
        env=dict(os.environ, PARTDOWN_OBSERVED_SOURCES=str(files)),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--compiler", type=Path, default=ROOT.parent / "partup/target/release/partup"
    )
    parser.add_argument(
        "--adapter",
        type=Path,
        default=ROOT / "original/target/release/partdown-original",
    )
    parser.add_argument("--jobs", type=int, default=4)
    run(**vars(parser.parse_args()))
