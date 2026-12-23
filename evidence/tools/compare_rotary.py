"""Compare source and translated STEP mass properties without benchmark answers."""

import argparse
import csv
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader


def measure(source):
    with tempfile.TemporaryDirectory() as directory:
        step = Path(directory) / "part.step"
        subprocess.run(
            ["uppart", "build", source, "-o", step],
            check=True, stdout=subprocess.DEVNULL, timeout=30,
        )
        reader = STEPControl_Reader()
        if reader.ReadFile(str(step)) != IFSelect_RetDone or not reader.TransferRoots():
            raise ValueError(f"Cannot read STEP for {source}")
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(reader.OneShape(), props, 1e-10)
        return props.Mass(), props.CentreOfMass()


def compare(stem, original, translated):
    name = stem + ".part"
    a, p = measure(original / name)
    b, q = measure(translated / name)
    return stem, a, b, abs(a - b) / abs(a), p.Distance(q)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("translated", type=Path)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--changes", type=Path, default=Path("scores/rotary-changes.csv"))
    args = parser.parse_args()
    with args.changes.open() as f:
        names = [r["program"] for r in csv.DictReader(f)]
    run = partial(compare, original=args.original, translated=args.translated)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["program", "original_volume", "translated_volume",
                     "relative_change", "centroid_shift_mm"])
    with ProcessPoolExecutor(args.jobs) as pool:
        writer.writerows(pool.map(run, names))
