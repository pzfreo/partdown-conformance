"""Classify unresolved work from the archived ledgers, without running any case."""
from collections import Counter
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent/"coverage"
EVIDENCE = "Insufficient language evidence"
TRANSLATION = "Missing translation coverage"
INFRA = "Conformance infrastructure problem"
COMPILER = "Independently reproducible compiler defect"

with (HERE.parents[2]/"diagnostics/projected/edits.csv").open() as f:
    TWO_DISTANCES={r["id"] for r in csv.DictReader(f) if r["operation"]=="chamfer_two"}

# A capability needed for a general solution, not an impossibility claim.
EVIDENCE_GAPS = {
    "Asymmetric bevels": "Two independent setbacks with varying ruling length. See diagnostics/skew-setbacks",
    "Spline boundaries": "Exact spline degree, control data, knots and endpoint behaviour",
    "Conic profiles": "Weighted conic or exact unequal-axis section",
    "Height fields": "Bicubic height field needs control poles. See diagnostics/curve-inventory/grid.csv and PartUp #92",
    "Lofts": "Smooth section interpolation and correspondence",
    "Path sweeps": "Moving section frame, path and twist",
    "Variable or noncircular blends": "Radius law or specified conic or curvature-continuous section",
    "Corner transitions": "Joining patch for unequal radii, setbacks or curvature constraints",
    "Sewing": "Sew supplied faces into a solid while retaining their topology",
    "Affine transforms": "General affine image of curved stock",
    "Face deletion and healing": "Continuation of the noncircular conic beyond the closing face",
}
CONSTRUCTIONS = {
    "Joined solid edges": "Follow the contact curves between intersecting solids",
    "Cut or nested solid edges": "Trim the contact locus against earlier cuts and adjacent faces",
    "Curved prism edges": "Construct a smooth corner where a rolling centre turns or a boundary pinches",
    "Partial or successive edge sets": "Continue a rolling centre across earlier rounds",
    "Changing edge continuity": "Resolve varying contact or convexity along a single selected edge",
    "Turned rim edits": "Trace the wall contact along the turned surface",
    "Other solid offsets": "Validate the outer spindle sheet before expanding",
    "Revolutions and axis contact": "Clip the partial revolution while preserving the axis contact",
    "Meeting rounds": "Preserve the short flat and moved joins, see PartUp issues 3 and 4",
}
SPECIAL = {
    "fillet-g2": (EVIDENCE, "Order 2 rational section between plane contacts. See diagnostics/curve-inventory/sections.md"),
    "fillet-setbacks-g2": (EVIDENCE, "Equal-area order 2 section and G2 joining patch. See diagnostics/curve-inventory/sections.md"),
    "fillet-variable-radius-along-an-arc": (EVIDENCE, "Spiral and helical contact curves. See diagnostics/curve-inventory/sections.md"),
    "fillet-variable-dies-out-where-its-faces-touch": (EVIDENCE, "Radius varies with arc length on crossed cylinders. See diagnostics/curve-inventory/sections.md"),
    "helices": (TRANSLATION, "Apply the inverse tool attachment to triangular sections. See round 73"),
    "lofts": (COMPILER, "Moved intersection requires a placed loft of parallel sections. See PartUp #20"),
    "lofts-equal-curved-sections": (TRANSLATION, "Map equal sections to a 12 by 6 ellipse extrusion and verify the Boolean tools on c310fa9"),
    "conic-profiles": (EVIDENCE, "Exact hyperbolic arc with weight greater than one. See round 77"),
    "fillet-conic": (EVIDENCE, "Hyperbolic shoulder with weight greater than one. See round 76"),
    "sweeps": (EVIDENCE, "Reverse subtraction needs placed partial turns or a cut along both adjoining radii"),
    "blend-post-foot-on-a-ball-by-kind": (EVIDENCE, "G2 wall-to-sphere transition"),
    "fillet-square-hole-rim-in-a-ball": (EVIDENCE, "Conic blend at the sphere and pocket wall"),
    "fillet-down-the-crease-of-two-earlier-rounds": (EVIDENCE, "Ball centre on an ellipse in the diagonal plane"),
    "fillet-down-the-crease-by-a-leaning-wall": (EVIDENCE, "Rolling sweep between two prior rounds on inclined stock"),
    "fillet-drafted-l-rounded-all-over": (TRANSLATION, "Offset the re-entrant drafted wall and join unequal corner sections"),
    "fillet-crowned-bar-on-a-hub-in-two-calls": (TRANSLATION, "Intersect the later rolling path with the previously rounded crown"),
    "fillet-corner-radius-equals-round": (TRANSLATION, "Preserve the small finite top radius through all polygon joins"),
    "horn-tori": (TRANSLATION, "Retain the singular contact through the Boolean operation"),
}


def reader_controls():
    """Track the original diagnostic set even after independent translations pass."""
    result = set()
    for file in ("round39.csv","matched.csv","expanded.csv"):
        with (HERE.parents[2]/"diagnostics/outer-sheet"/file).open() as f:
            for row in csv.DictReader(f):
                if row["diagnostic_only"]=="pass":
                    assert (row.get("diagnostic_result") or row.get("result"))=="1e-7"
                    assert row.get("pinned","fail")=="fail" and row["id"] not in result
                    result.add(row["id"])
    # One new spindle and one repeat. A third passes with both readers.
    with (HERE/"round48/outcomes.csv").open() as f:
        pinned = {r["id"]:r["outcome"] for r in csv.DictReader(f)}
    with (HERE.parents[2]/"diagnostics/outer-sheet/round48.csv").open() as f:
        sample = list(csv.DictReader(f))
    assert len(sample)==9 and {r["id"] for r in sample}==pinned.keys()
    recovered = set()
    for row in sample:
        i = row["id"]
        if row["diagnostic_only"] != pinned[i]:
            assert pinned[i]=="fail" and row["diagnostic_only"]=="pass" and row["result"]=="1e-7"
            recovered.add(i)
    assert len(recovered)==2 and len(result & recovered)==1
    return result | recovered


def blocker(r, controls):
    i = r["id"]
    name = i.rsplit("-",1)[0]
    family = r["historical_family"]
    last = r["isolated"] or r["combined"]
    if r["isolated_batch"]=="round106":
        assert name=="spline-prisms"
        if last=="timeout":
            return INFRA, "Boolean with both prism caps reversed exceeded 60 seconds. See round 106"
        return TRANSLATION, "Reversing both prism caps did not resolve the nested Boolean. See round 106"
    if name in ("chamfer-loft-caps","fillet-loft-caps"):
        if i.endswith(("eedc3e82aac96fb9","7dd29062ee086f01","47cf70b3e7dd3cf8")):
            return EVIDENCE, "Unequal bevel on a tapered spline wall needs two contact distances. See diagnostics/extended"
        if r["isolated_batch"]=="round104":
            assert last=="refused"
            return TRANSLATION, "Tapered stock built. Isolate "+name.split("-")[0]+" contact across sectors. See PartUp #88"
        return TRANSLATION, "No successful tapered edit triple for expansion. See round 104 and PartUp #88"
    if r["isolated_batch"]=="round102":
        if i.endswith("61a18637"):
            assert last=="timeout"
            return INFRA, "Common interval passed live but its moved intersection timed out on replay. See round 102"
        if last=="timeout":
            return INFRA, "Moving the rounded periodic prism exceeded 60 seconds. See round 102"
        assert last=="refused"
        if i.endswith("5b8be5c1"):
            return INFRA, "Distance after common-interval clipping failed in the judge on a plane face split. See round 102"
        if name=="spline-prisms":
            return TRANSLATION, "Isolate the rotated nested Boolean after the two prism operands. See diagnostics/placements"
        return TRANSLATION, "Curved chamfer refused on the periodic prism. See diagnostics/placements"
    if r["isolated_batch"]=="round103" and name.startswith("part-gear-helical-"):
        return INFRA, "Helical tooth spaces exceeded 60 seconds while making the base. See round 103"
    if r["isolated_batch"]=="round103" and "-sharp-corner-" in i:
        if last=="timeout":
            return INFRA, "Sharp lens fillet exceeded 60 seconds. See round 103"
        return TRANSLATION, "Isolate the refused lens edge treatment. See diagnostics/drive"
    if i in ("sweeps-twisted-45d01cd83ce270d5","sweeps-twisted-b9dd1be5123dbfad"):
        return INFRA, "Both moved intersections exceeded 60 s independently. See round 89 supplements and PartUp #72"
    if i in ("fillet-surface-pair-matrix-27ef7435cbd0795b","fillet-surface-pair-matrix-77c4901027456ee0"):
        order = 3 if i.endswith("795b") else 2
        return EVIDENCE, f"Generalized order {order} profile with negative shape parameter"
    if i in ("fillet-surface-pair-matrix-ed67d6856de13359","fillet-surface-pair-matrix-bc42242bc197e2e8"):
        return EVIDENCE, "Hyperbolic face with conic weight above one before the rolling fillet"
    if name=="fillet-uneven-corners":
        if r["isolated_batch"]=="round91":
            return INFRA, "Unit-slope shoulder with missing STEP mass. See round 91 and diagnostics/loft-mass"
        if r["isolated_batch"]=="round87":
            return INFRA, "Missing STEP mass on the small spherical junction alternative. See round 87 and diagnostics/loft-mass"
        if r["isolated_batch"] in ("round86","extend86"):
            return INFRA, "Long join with missing STEP mass. See diagnostics/loft-mass and round 86"
        if r["isolated_batch"]=="round85":
            return INFRA, "Fixed-slope join with missing STEP mass. See diagnostics/loft-mass and round 85"
        if r["isolated_batch"]=="round84":
            return INFRA, "STEP mass unavailable at loft shoulders in the narrow variant. See round 84"
        return TRANSLATION, "No qualified triple for changing radii. See rounds 84 and 85"
    if name == "paraboloid-tips":
        return COMPILER, "Symmetric quadratic needs a half-window before revolution. See PartUp #55"
    if name.startswith("part-gears-meshing-"):
        return INFRA, "Both gears build but their union exceeds the 60 s budget. See rounds 80, 82, 89 and 103"
    if name.startswith(("part-gear-spur-", "part-gear-internal")):
        return TRANSLATION, "Restore oblique ellipse segments over each tooth chord. See diagnostics/spun-cut"
    if name.endswith("-cut-across-a-knot-then-blended"):
        return EVIDENCE, "Two extruded cubic spans meeting at a double knot. See diagnostics/curve-inventory/sections.md"
    if name.endswith(("-ends-on-a-curved-spline-face","-across-a-repeated-knot")):
        return EVIDENCE, "Bicubic height net curved in both directions. See diagnostics/curve-inventory"
    if name == "sweeps-spline" or name.endswith("-sweep-path-caps"):
        return EVIDENCE, "Nonplanar cubic path with prescribed section transport. See diagnostics/curve-inventory"
    if r["isolated_batch"] in ("round97","extend96","extend97"):
        if last=="timeout":
            return INFRA, "Nested Boolean exceeded 60 s. See "+r["isolated_batch"]
        return TRANSLATION, "Isolate the refused nested Boolean. See "+r["isolated_batch"]
    if r["isolated_batch"] in ("round98","round99","extend99"):
        if last=="timeout":
            return INFRA, "Projected edge treatment exceeded 60 s. See "+r["isolated_batch"]
        if "knot" in name:
            return TRANSLATION, "Ambiguous point at the knot. Select the shared chain by feature names"
        if name=="chamfer-spline-against-spline":
            return TRANSLATION, "Isolate curved chamfer end contact beyond the end face. See round 98"
        return TRANSLATION, "Isolate the sloped rim treatment. See round 99"
    if r["isolated_batch"]=="round101":
        if last=="timeout":
            return INFRA, "Mitre of two separately rounded spline walls exceeded 60 seconds. See diagnostics/mitres"
        assert last=="refused"
        return TRANSLATION, "Isolate the refused single-wall round before joining the two pockets. See diagnostics/mitres"
    if r["isolated_batch"]=="round100":
        assert last=="refused" and name=="chamfer-spline-walls-at-a-sharp-corner"
        return TRANSLATION, "A single projected boss chamfer fails before the mitre. Compare #77 before attribution"
    if r["isolated_batch"]=="round95":
        if last=="timeout":
            return INFRA, "Boss fillet exceeded 60 seconds in both modes. See round 95"
        assert last=="refused"
        if name.startswith("chamfer"):
            return TRANSLATION, "Isolate the curved end-face refusal on the raised spline lens. See round 95"
        return COMPILER, "Pocket fillet needs tangent patches at sharp ends. See PartUp #79 and diagnostics/projected/pocket"
    if r["isolated_batch"]=="round94":
        if last=="timeout":
            return INFRA, "Moved upper fillet exceeded 60 seconds. See round 94"
        assert last=="refused" and name=="fillet-spline-against-spline"
        return COMPILER, "Convex seam contact crosses a tangent wall join. See PartUp #78 and diagnostics/projected/seam"
    if name=="spline-prisms":
        if r["isolated_batch"]=="round96":
            return TRANSLATION, "Common slab cut misses stock. Try the reversed nested complement in round 97"
        if i=="spline-prisms-b7f34ce861a18637":
            return INFRA, "Moved intersection exceeded 60 s live. Standalone passed. See round 93"
        if i=="spline-prisms-e208828cf6a3dadf":
            return TRANSLATION, "Near-aligned difference refused at the lower cap. Isolate the split before attributing a defect"
        if r["isolated_batch"]=="extend93":
            if r["isolated"]=="timeout":
                return INFRA, "Union exceeded 60 s in both modes. See the round 93 expansion"
            return TRANSLATION, "Union refused on a singly used edge. Isolate the operand before attribution"
        if r["isolated_batch"]=="round92":
            return TRANSLATION, "Projected prisms exported. Near-aligned union fails on a face split. Try a different Boolean construction"
        return TRANSLATION, "Project tilted cubic lofts, continuing the polynomial before clipping to its sector. See diagnostics/projected"
    if name in ("fillet-spline-prism-rim","fillet-spline-against-spline",
                "fillet-spline-walls-at-a-sharp-corner","chamfer-spline-walls-at-a-sharp-corner",
                "fillet-sloped-rim","part-machined-plate-cam"):
        return TRANSLATION, "Apply the requested edits to a projected spline prism. See diagnostics/projected"
    if name in ("chamfer-spline-prism-rim","chamfer-spline-against-spline","fillet-spline-walls-chamfer-two"):
        if i in TWO_DISTANCES:
            return EVIDENCE, "Projected stock available. Need unequal setbacks on a curved wall. See diagnostics/projected/edits.csv and PartUp #89"
        return TRANSLATION, "Try an equal chamfer on projected stock. See diagnostics/projected/rim"
    if family == "Spline boundaries":
        degree = 5 if name=="fillet-surface-pair-matrix" else 3
        if degree==3:
            return EVIDENCE, "Periodic cubic. The projected straight extrusion does not construct the turned profile"
        return EVIDENCE, f"Periodic degree {degree} profile with uniform knots. See diagnostics/curve-inventory"
    if family == "Affine transforms":
        from rims import STRETCHED_CONES
        if i in STRETCHED_CONES or i in (
            "transform-limits-527a02810ad38d19", "transform-limits-8dbbd85d3db2920e"
        ):
            return COMPILER, "Parallel placed lofts for affine cone sections rejected on c310fa9. See PartUp #20"
        return EVIDENCE, "General affine image of a sphere or torus needs a non-axisymmetric quadric or quartic"
    if name == "fillet-analytic-pairs-ring-ring" and last == "refused":
        return TRANSLATION, "Reversed seam rejected for rolling sections. Original seam had B15 ambiguity. See round 60"
    if name == "clear-inside-the-box" and r["isolated_batch"] in ("round69","round82"):
        return INFRA, "B9 unresolved through thin walls. See diagnostics/thin-tube"
    if name == "chamfer-analytic-pairs-ring-ring" and r["isolated_batch"] in ("round69","round82"):
        return INFRA, "Diagonal and quarter-turn seams leave B15 ambiguous. Reflected seam separately fails #27"
    if i in controls:
        assert last=="fail"
        return INFRA, "Cleared only by diagnostic outer-sheet filtering"
    if name == "tangent-to-axis" and r["isolated_batch"]=="round48":
        return COMPILER, "Partial horn trim still refused on c310fa9. See PartUp #15"
    if i == "chamfer-analytic-pairs-ring-ring-28972a50a0fcc67f":
        return COMPILER, "Reflected ring chamfer breaks a trim loop. See PartUp #27"
    if name == "horn-tori" and r["isolated_batch"]=="round66":
        return INFRA, "B26 extra hit inside a STEP face hole. See diagnostics/horn-ray"
    if name == "horn-tori" and r["isolated_batch"]=="round61":
        return TRANSLATION, "Full horn union refused with semicircles, quarter arcs had B26 extra crossing"
    if name == "horn-tori" and r["isolated_batch"]=="round48":
        return INFRA, "B26 extra crossing after splitting at quarter circles, cause unassigned"
    if name == "fillet-pocket-floor-loop-tight":
        return TRANSLATION, "Test the #9 floor and walls selector on the tight loop after its c310fa9 control passed"
    if name == "lofts-smooth":
        return EVIDENCE, "Need a smooth arbitrary-pose loft through circular stations. The waist control has a crease"
    if last == "fail":
        if name in ("fillet-crossing-an-earlier-round-tight","fillet-chains-tight","fillet-pocket-floor-loop-tight",
                    "fillet-top-loop-with-tight-corners","fillet-second-round-wider-than-the-first"):
            return TRANSLATION, "Q11 detected a crease at the end of the pivoting ball"
        if name == "near-coincident-boxes":
            return INFRA, "B1 mass unavailable for the near-coincident difference, cause unassigned"
        if name == "offset-tori-past-the-hole":
            return INFRA, "B15 outer spindle ray includes an excluded sheet, see spindle diagnostic"
        if name == "fillet-down-the-crease-wider":
            if r["isolated_batch"] in ("round40","round48","round49","round61"):
                return INFRA, "Q11 missing ray answers on the near-equal room"
            return INFRA, "Q10 ambiguous point on the wider room, cause unassigned"
        if name in ("lemons-and-apples", "clear-inside-the-box"):
            return INFRA, "B9 ambiguous STEP point, inspect sheet selection and trims"
        return INFRA, "B15 ambiguous STEP point, inspect sheet selection and trims"
    if name.startswith(("fillet-elliptic-", "chamfer-elliptic-")):
        return TRANSLATION, "Use the #6 ellipse profile and verify edge selection and finishing on c310fa9"
    if family == "Helices and threads" and name != "helices":
        if name.startswith("part-gear-helical-"):
            return INFRA, "Helical patches and the repeated tooth-space tool exceed 60 s on 0.2.2. See round 89"
        if name.startswith("thread-runout-"):
            return TRANSLATION, "Apply the round 73 inverse attachment to the axial thread interval and core"
        return TRANSLATION, "Adapt the round 42 trapezoidal thread to this stock and its finishing operations"
    if name in ("fillet-post-hole-in-a-leaning-wall", "fillet-post-sunk-into-a-leaning-wall"):
        return COMPILER, "Combining three edge witnesses fails to parse on c310fa9. See PartUp #16"
    if name == "fillet-pipe-tee-junction":
        return TRANSLATION, "Verify selection of the pipe contact loop on joined and bored tees"
    if name in SPECIAL:
        return SPECIAL[name]
    if family in EVIDENCE_GAPS:
        return EVIDENCE, EVIDENCE_GAPS[family]
    return TRANSLATION, CONSTRUCTIONS[family]


def rows(file):
    with (HERE/file).open() as f:
        return list(csv.DictReader(f))


def main():
    cases = rows("cases.csv")
    assert len(cases) == len({r["id"] for r in cases}) == 5217
    outstanding = [r for r in cases if r["combined"] not in ("pass","excluded")
                   and r["isolated"] != "pass"]
    counts = Counter(r["id"].rsplit("-",1)[0] for r in outstanding)
    assert counts == {r["generator"]: int(r["unresolved_modelling_cases"])
                      for r in rows("generators.csv") if int(r["unresolved_modelling_cases"])}
    controls = reader_controls()
    assert len(controls) == 23
    # The diagnostic build never earns credit. Retire a blocker only
    # when a new standalone translation passes the pinned reader.
    resolved = {r["id"] for r in cases if r["isolated_batch"] in ("round67", "extend67", "round68", "extend68", "round69")
                and r["isolated"] == "pass" and r["isolated_result"] == "1e-7"}
    assert controls - resolved <= {r["id"] for r in outstanding}
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(["id","classification","investigation","last_record","outcome"])
    for r in outstanding:
        writer.writerow([r["id"],*blocker(r, controls),r["isolated_batch"] or "combined",
                         r["isolated"] or r["combined"]])


if __name__ == "__main__":
    main()
