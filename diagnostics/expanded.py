"""Check every exported STEP that failed point or mass checks with OCCT."""

import argparse
import csv
import json
import sys
from pathlib import Path

from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepGProp import BRepGProp
from OCP.gp import gp_Pnt
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_OUT, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS


def measure(row, path):
    r = STEPControl_Reader()
    if r.ReadFile(str(path)) != IFSelect_RetDone or not r.TransferRoots():
        raise ValueError(f"Cannot read {path}")
    shape = r.OneShape()
    valid = BRepCheck_Analyzer(shape, True).IsValid()
    exp = TopExp_Explorer(shape, TopAbs_SOLID)
    solids = []
    while exp.More():
        solids.append(TopoDS.Solid_s(exp.Current()))
        exp.Next()
    if not solids:
        raise ValueError(f"No solids in {path}")
    probes = row.get("points", [])
    classifiers = [BRepClass3d_SolidClassifier(s) for s in solids]
    errors = 0
    for p, want in probes:
        sides = []
        for c in classifiers:
            c.Perform(gp_Pnt(*p), 1e-7)
            sides.append(c.State())
        if TopAbs_IN in sides:
            got = "In"
        elif TopAbs_ON in sides:
            got = "On"
        elif all(side == TopAbs_OUT for side in sides):
            got = "Out"
        else:
            got = "Unknown"
        errors += got != want
    values = []
    for key, fn in [
        ("volume", BRepGProp.VolumeProperties_s),
        ("area", BRepGProp.SurfaceProperties_s),
    ]:
        props = GProp_GProps()
        fn(shape, props, 1e-10)
        ref = row[key]
        values.extend(
            [
                props.Mass(),
                "" if ref is None else abs(props.Mass() - ref) <= row[key + "_limit"],
            ]
        )
    return [row["stem"], valid, len(solids), len(probes), errors, *values]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("steps", type=Path)
    args = parser.parse_args()
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "stem",
            "valid",
            "solids",
            "points",
            "point_errors",
            "volume",
            "volume_matches",
            "area",
            "area_matches",
        ]
    )
    for r in json.loads(args.report.read_text())["entries"]:
        if r["status"] in {"points", "read"}:
            w.writerow(measure(r, args.steps / (r["stem"] + ".step")))


if __name__ == "__main__":
    main()
