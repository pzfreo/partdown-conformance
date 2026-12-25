"""Regenerate the open B18/B22 ledger without executing any test."""
import csv
import sys
from pathlib import Path
from collections import Counter

from supplements import read

EVIDENCE = "Insufficient language evidence"
TRANSLATION = "Missing translation coverage"
COMPILER = "Independently reproducible compiler defect"

# A native import refusal cannot be inferred from an adapter rejection.
# Springcraft permits recovery of held components and collapsed box edges.
OPEN = {
    "fixture-assembly-missing-part": (TRANSLATION, "Resolve only the held occurrences. See HeldOrRefused in generate/files.rs"),
    "fixture-box-zero-length-edge": (TRANSLATION, "Contract the zero-length edge and preserve the closed solid. See generate/files.rs"),
    "fixture-void-outside": (COMPILER, "Need native STEP input to test shell containment. See PartUp #80"),
    "fixture-hyperbola-prism": (EVIDENCE, "Exact hyperbolic section needs a rational arc or equivalent. See exchange/components"),
    "step-nist": (TRANSLATION, "Recover the boundary and placements from public STEP input. Grade only by the NIST checks"),
    "blend-on-a-self-touching-edge": (TRANSLATION, "Retain the common edge and its four incident faces through edge selection"),
    "dips-past-axis": (TRANSLATION, "Preserve the interior radial minimum. Require an axis diagnostic. See rejections/folds"),
    "invalid-constructions": (TRANSLATION, "Preserve the crossed outer wire or exterior inner wire. See rejections/planes"),
    "invalid-new-acts": (EVIDENCE, "Need unequal simultaneous edge radii or an endpoint radius law"),
    "invalid-points": (EVIDENCE, "Face offset needs an explicit off-surface point selector"),
    "self-crossing-curved-profiles": (TRANSLATION, "Preserve the intersecting or retraced arcs. Unsupported profiles earn no credit"),
    "slab-past-its-limit": (EVIDENCE, "Need the specified bicubic height control net before testing the limit"),
    "variable-fillet-on-a-closed-chain": (EVIDENCE, "Need the endpoint radius law on a closed circular rim"),
    "fixture-sew-two-squares": (EVIDENCE, "Need face sewing with a solid closure requirement"),
}


def nist_task(item):
    code = item["source"].split("nist_")[1][:6].upper()
    summary = (f'{code} has {item["faces"]} faces and {item["cylinder_directions"]} '
               'cylinder directions. ')
    if int(item["splines"]):
        return summary+f'Recover {item["splines"]} trimmed spline faces and their adjoining supports'
    if int(item["tori"]):
        return summary+f'Trace {item["tori"]} toroidal and {item["spheres"]} spherical faces through the blends'
    if int(item["cones"]):
        return summary+"Reconstruct bore contacts and conical openings"
    return summary+"Reconstruct intersecting bores and their planar exits"


def main():
    rows = read("supplements.csv")
    if len(rows) != 428 or rows.keys() != read("families/exclusions.csv").keys():
        raise ValueError("supplement IDs differ from the published exclusions")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["id", "published_exclusion", "classification", "investigation"])
    counts = Counter()
    with (Path(__file__).resolve().parents[1]/"diagnostics/nist/surfaces.csv").open() as f:
        surfaces = {item["id"]:item for item in csv.DictReader(f)}
    assert len(surfaces)==27 and surfaces.keys()<=rows.keys()
    with (Path(__file__).parent/"rejections/winding/selection.csv").open() as f:
        winding = {item["id"]:item["family"] for item in csv.DictReader(f)}
    for i, row in sorted(rows.items()):
        if row["supplement_result"]:
            continue
        classification, investigation = OPEN[i.rsplit("-", 1)[0]]
        if i.startswith("step-nist-"):
            investigation = nist_task(surfaces[i])
        if i in winding:
            if winding[i]=="Meridian":
                investigation = "Ellipse union refused before the axis check. See rejections/winding"
            else:
                investigation = "Crossing located but reported as unsupported. See PartUp #86 and rejections/winding"
        counts[classification] += 1
        writer.writerow([i, row["published_exclusion"], classification, investigation])
    print(counts, file=sys.stderr)


if __name__ == "__main__":
    main()
