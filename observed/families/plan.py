"""Freeze a stratified three-case sample per modelling obstacle before testing."""

import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def family(row):
    name = row["id"][:-17]
    reason = row["reason"]
    category = row["category"]
    if category == "step":
        if name.startswith("chain-"):
            return "STEP round trips"
        if name.startswith("step-tessellated"):
            return "STEP meshes"
        if name.startswith("step-nist"):
            return "STEP external files"
        return "STEP solid import"
    if row["outcome"] == "excluded":
        if category == "constructions":
            return "Invalid construction"
        if category == "modify":
            return "Invalid edit"
        if name.startswith("invalid-"):
            return "Invalid edge selection or size"
        return "Edge treatments beyond limits"
    if category == "modify":
        if name.startswith("delet"):
            return "Face deletion and healing"
        if "sew" in name:
            return "Sewing"
        if name.startswith("thicken"):
            return "Thickening"
        if name in ("transform-limits", "stretches"):
            return "Affine transforms"
        if name in ("chain-offset-after-cut", "offset-past-holes"):
            return "Drilled plate offsets"
        if name in ("offsets", "offset-cones-to-apex"):
            return "Cone offsets"
        if "offset" in name and name != "closing-offsets":
            return "Other solid offsets"
        if name == "shelled-rounds":
            return "Rounded prism shells"
        if "shell" in name:
            return "Complex shells"
        return "Selected face movement"
    if (
        "spline" in name
        or "knot" in name
        or "profile spline" in reason
        or "profile gn" in reason
    ):
        return "Spline boundaries"
    if "profile conic" in reason:
        return "Conic profiles"
    if "slab" in name or "primitive slab" in reason:
        return "Height fields"
    if "loft" in name:
        return "Lofts"
    if "sweep" in name or "primitive sweep" in reason:
        return "Path sweeps"
    if category == "constructions" and name != "helices":
        return "Revolutions and axis contact"
    if (
        name == "helices"
        or "thread" in name
        or "screw" in reason
        or name.startswith(("part-fasteners", "part-gear-helical"))
    ):
        return "Helices and threads"
    if category == "parts":
        return "Compound engineering parts"
    if name in ("rounded-prisms", "rounded-boxes"):
        return "All edges of convex prisms"
    if (
        "plate-all-edges" in name
        or "meeting" in reason
        or "finish reaches axis" in reason
    ):
        return "Meeting rounds"
    if name in ("fillet-variable", "fillet-g2", "fillet-conic") or "variable" in name:
        return "Variable or noncircular blends"
    if "uneven-corners" in name or "setbacks" in name:
        return "Corner transitions"
    if name in ("fillet-faces", "full-rounds"):
        return "Face driven blends"
    if "turned" in name or "meridian" in reason or "right-angle finish" in reason:
        return "Turned rim edits"
    if (
        name.startswith("chamfer-two-")
        or "straight-sided prism" in reason
        or "curved bevel" in reason
    ):
        return "Asymmetric bevels"
    if "nonpolygonal" in reason or "Repeated polygon" in reason:
        return "Curved prism edges"
    if "aligned arms" in reason:
        return "Joined solid edges"
    if "composite" in reason:
        return "Cut or nested solid edges"
    if "unavailable" in reason:
        return "Changing edge continuity"
    return "Partial or successive edge sets"


def select(rows):
    # Spread across the three most frequent upstream generators. If there
    # are fewer, use the same rotation with the next unused ID.
    groups = defaultdict(list)
    for row in sorted(rows, key=lambda r: r["id"]):
        groups[row["id"][:-17]].append(row["id"])
    order = sorted(groups, key=lambda k: (-len(groups[k]), k))
    chosen = []
    while len(chosen) < 3:
        for key in order:
            if groups[key]:
                chosen.append(groups[key].pop(0))
                if len(chosen) == 3:
                    return chosen
        if not any(groups.values()):
            raise ValueError("fewer than three cases")


def plan(source, output):
    groups = defaultdict(list)
    with source.open() as f:
        for row in csv.DictReader(f):
            if row["outcome"] in {"unsupported", "excluded"}:
                groups[family(row)].append(row)
    counts = Counter(r["outcome"] for rows in groups.values() for r in rows)
    if (
        counts != {"unsupported": 1959, "excluded": 428}
        or len({r["id"] for rows in groups.values() for r in rows}) != 2387
    ):
        raise ValueError("expected baseline 133fbad")
    with output.open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["family", "id", "category", "baseline", "matched_roles", "sample"])
        for name, rows in sorted(groups.items()):
            sample = select(rows)
            for r in sorted(rows, key=lambda r: r["id"]):
                w.writerow(
                    [
                        name,
                        r["id"],
                        r["category"],
                        r["outcome"],
                        r["matched_roles"],
                        sample.index(r["id"]) + 1 if r["id"] in sample else "",
                    ]
                )


if __name__ == "__main__":
    import sys

    plan(Path(sys.argv[1]), Path(sys.argv[2]))
