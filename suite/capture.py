"""Re-record the pinned live translation in a fresh suite directory."""

import argparse
from pathlib import Path
import shutil

from run import ROOT, run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", type=Path, required=True)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    args.suite.mkdir()
    shutil.copyfile(ROOT / "suite/inventory.csv", args.suite / "inventory.csv")
    run(args.suite, args.compiler, args.out, jobs=args.jobs, mode="record")
