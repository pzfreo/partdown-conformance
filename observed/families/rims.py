"""Record the next frozen pilot samples and replay without translation."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import argparse
import csv
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "suite"))
from run import ADAPTER, batch, inventory, write  # noqa: E402


ROUNDS = tuple(f"round{i}" for i in range(1, 107))
# Parent pilot and number of remaining cases at the frozen baseline.
BATCHES = {
    "extend106": ("round106", 3),
    "extend105": ("round105", 2),
    "extend97": ("round97", 6),
    "extend96": ("round96", 7),
    "extend99": ("round99", 2),
    "extend93": ("round93", 20),
    "extend91": ("round91", 4),
    "extend88": ("round88", 15),
    "extend1": ("round1", 111), "extend2": ("round2", 103),
    "extend4": ("round4", 5), "extend5": ("contacts", 250),
    "extend7": ("round7", 40), "extend8": ("round8", 9),
    "extend9": ("round9", 12), "extend10": ("round10", 13),
    "extend11": ("round11", 8), "extend12": ("round12", 11),
    "extend13": ("round13", 6), "extend14": ("round14", 20),
    "extend15": ("round15", 5), "extend16": ("round16", 7),
    "extend17": ("round17", 15), "extend18": ("round18", 14),
    "extend19circles": ("round19", 1),
    "extend19": ("round19", 3),
    "extend20": ("round20", 5),
    "extend21": ("round21", 18),
    "extend22": ("round22", 3),
    "extend23": ("round23", 7),
    "extend24": ("round24", 4),
    "extend25": ("round25", 2),
    "extend28": ("round28", 2),
    "extend29": ("round29", 4),
    "extend30": ("round30", 2),
    "extend31": ("round31", 14),
    "extend32": ("round32", 14),
    "extend33": ("round33", 7),
    "extend34": ("round34", 2),
    "extend35": ("round35", 3),
    "extend36": ("round36", 8),
    "extend38": ("round38", 2),
    "extend42": ("round42", 1),
    "extend44": ("round44", 6),
    "extend45": ("round45", 10),
    "extend46": ("round46", 1),
    "extend49": ("round49", 2),
    "extend50": ("round50", 11),
    "extend51": ("round51", 5),
    "extend52": ("round52", 7),
    "extend53": ("round53", 8),
    "extend54": ("round54", 2),
    "extend55": ("round55", 10),
    "extend57": ("round57", 7),
    "extend58": ("round58", 2),
    "extend59": ("round59", 4),
    "extend60": ("round60", 1),
    "extend64": ("round64", 3),
    "extend65": ("round65", 12),
    "extend66": ("round66", 1),
    "extend67": ("round67", 4),
    "extend68": ("round68", 1),
    "extend72": ("round72", 1),
    "extend73": ("round73", 19),
    "extend74": ("round74", 10),
    "extend75": ("round75", 4),
    "extend78": ("round78", 6),
    "extend79": ("round79", 1),
    "extend81": ("round81", 15),
    "extend83": ("round83", 11),
    "extend86": ("round86", 3),
    "extend56": ("round56", 5),
}
EXPANSIONS = {k: v[0] for k, v in BATCHES.items()}
SUBGROUPS = {"round88", "round87", "round86", "round85", "round84", "round83", "round81", "round79", "round78", "round75", "round74", "round73", "round72", "round66", "round65", "round64", "round60", "round59", "round20", "round21", "round23", "round24", "round25", "round28", "round30", "round32", "round35", "round36", "round38", "round56", "round57", "round58", "round53", "round54"}


def group26(i):
    """Group by construction independently of the historical inventory."""
    name = i.rsplit("-", 1)[0]
    if name == "fillet-plate-all-edges-at-half-thickness":
        return "Thin-wall plates"
    if name in ("fillet-onto-an-earlier-round-turned", "fillet-rides-a-rim-turned"):
        return "Turned profiles"
    if name in ("fillet-corner-radius-equals-round",
                "fillet-corners-rounded-by-a-call-then-the-top-loop"):
        return "Rounded polygon rims"
    raise ValueError("unexpected round 26 generator")


def group35(i):
    name = i.rsplit("-",1)[0]
    if name in ("fillet-tangent-run-on-into-other-convexity", "fillet-rim-round-ending-at-a-cusp",
                "fillet-slight-kinks-between-arcs"):
        return name
    raise ValueError("unexpected round 35 generator")


def group34(i):
    name = i.rsplit("-",1)[0]
    if name in ("fillet-crowned-bar-on-a-hub-in-one-call", "fillet-crowned-bar-on-a-hub-in-two-calls",
                "fillet-crowned-bar-side-rounds-wider"):
        return name
    raise ValueError("unexpected round 34 generator")


def group33(i):
    if i.startswith("fillet-rim-onto-a-lone-eave-"):
        return "Lone ledge"
    if not i.startswith("fillet-eaves-under-a-rolled-rim-"):
        raise ValueError("unexpected round 33 generator")
    index = HERE / "coverage/extend5/cases" / i / "index.json"
    kind = json.loads(index.read_text())["steps"][0]["op"]
    return {"box": "Rounded uprights", "extrude": "Rounded footprint"}[kind]


def group32(i):
    name = i.rsplit("-",1)[0]
    if name in ("fillet-post-feet-on-a-ball", "blend-post-foot-on-a-ball-by-kind",
                "fillet-square-hole-rim-in-a-ball"):
        return name
    raise ValueError("unexpected round 32 generator")


def group31(i):
    name = i.rsplit("-",1)[0]
    if name in ("fillet-post-foot-on-a-ball", "chamfer-post-foot-on-a-ball",
                "chamfer-square-hole-rim-in-a-ball"):
        return name
    raise ValueError("unexpected round 31 generator")


def group29(i):
    return {"fillet-drafted-box-rims-at-the-corner-radius": "Drafted walls",
            "fillet-tilted-floor-rim-at-the-corner-radius": "Tilted floors",
            "horn-tori": "Horn seams",
            "tangent-to-axis": "Horn seams"}[i.rsplit("-",1)[0]]


def group28(i):
    return {"sweeps": "Separated bends",
            "horn-tori": "Horn sections",
            "tangent-to-axis": "Horn sections",
            "fillet-rim-takes-the-whole-end": "Finite flats"}[i.rsplit("-",1)[0]]


def group27(i):
    name = i.rsplit("-", 1)[0]
    if name == "fillet-rim-takes-the-whole-end":
        return "Dome limit"
    if name == "lemons-and-apples":
        return "Spindle profiles"
    if name in ("clear-inside-the-box", "hole-near-breaking"):
        return "Cylinders crossing plates"
    raise ValueError("unexpected round 27 generator")


def group36(i):
    with (HERE / "coverage/kinks.csv").open() as f:
        turns = {r["id"]: float(r["turn_radians"]) for r in csv.DictReader(f)}
    delta = turns[i]
    assert 0 < abs(delta) < 0.018
    if delta > 0:
        return "Crossing rounds"
    # The input angles jump from 1e-6 to 1e-5. Use a cut between
    # the two levels for grouping only. The construction uses both arcs.
    return "Near-tangent miters" if abs(delta)<2e-6 else "Outward miters"


def group37(i):
    if i.startswith("fillet-down-the-crease-wider-"):
        return "Wider uprights"
    if not i.startswith("fillet-down-the-crease-of-two-earlier-rounds-"):
        raise ValueError("unexpected round 37 generator")
    index = ROOT / "suite/cases" / i / "index.json"
    room = any(step["op"]=="difference" for step in json.loads(index.read_text())["steps"])
    return "Room corners" if room else "Convex creases"


def group38(i):
    with (HERE / "coverage/bends.csv").open() as f:
        row, = (r for r in csv.DictReader(f) if r["id"] == i)
    if float(row["gap"]) > 0:
        return "Short gaps"
    return {"1": "Round adjoining", "8": "Rounded square adjoining"}[row["section_edges"]]


def group40(i):
    return {"fillet-crowned-bar-on-a-hub-in-two-calls": "Two-call crowns",
            "fillet-down-the-crease-of-two-earlier-rounds": "Near-equal uprights",
            "fillet-down-the-crease-wider": "Near-equal uprights",
            "fillet-crossing-an-earlier-round-tight": "Tight crossings"}[i.rsplit("-",1)[0]]


def group41(i):
    with (HERE / "coverage/helices.csv").open() as f:
        row, = (r for r in csv.DictReader(f) if r["id"] == i)
    if row["edges"] == "4":
        return "Rectangular screws"
    if row["edges"] != "1":
        raise ValueError("need circular section")
    return "Long circular screws" if float(row["turns"]) > 2 else "Short circular screws"


def group42(i):
    return {"fasteners": "Spring hardware", "nut": "Internal threads",
            "socket": "Socket screws"}[i.split("-")[1]]


def group43(i):
    name = i.rsplit("-",1)[0]
    if name in ("part-hex-screw-m5x10","part-hex-screw-m6x16","part-hex-screw-m10x30"):
        return "Hex head screws"
    if name in ("thread-runout-m8", "thread-runout-m12", "thread-runout-m8-on-the-shank"):
        return "Threads starting on full shanks"
    if name in ("chamfered-threaded-rod", "part-molded-bottle-cap", "thread-runout-m12-on-the-cone"):
        return "Ridges starting on reduced walls"
    raise ValueError("other thread")


def group44(i):
    return {"fillet-plate-all-edges-at-half-thickness": "Thin plate rims",
            "fillet-corner-radius-equals-round": "Near-equal polygon rims",
            "fillet-top-loop-with-tight-corners": "Tight top loops"}[i.rsplit("-",1)[0]]


def group45(i):
    with (HERE/"coverage/chains.csv").open() as f:
        row, = (r for r in csv.DictReader(f) if r["id"]==i)
    n = int(row["turns"])
    assert i.startswith("fillet-chains-tight-") and 4 <= n <= 8
    return "Four turns" if n==4 else "Five or six turns" if n<=6 else "Seven or eight turns"


def group46(i):
    with (HERE/"coverage/crossings.csv").open() as f:
        row, = (r for r in csv.DictReader(f) if r["id"]==i)
    ratio = float(row["earlier_radius"])/float(row["rolling_radius"])
    assert 0 < ratio < 1
    if ratio < 0.4:
        return "Upright below 40 percent"
    return "Upright up to half" if ratio <= 0.5 else "Upright over half"


def group47(i):
    with (HERE/"coverage/adjoining.csv").open() as f:
        row, = (r for r in csv.DictReader(f) if r["id"]==i)
    if row["section_edges"]=="1":
        return "Circular bend pair"
    return "Square with tail" if float(row["tail"]) else "Square ending on bend"


def group48(i):
    name = i.rsplit("-",1)[0]
    if name in ("horn-tori","tangent-to-axis"):
        return "Pinched axis"
    if name=="offset-tori-past-the-hole":
        return "Offset spindles"
    assert name in ("clear-inside-the-box","fillet-down-the-crease-wider")
    return "Thin internal clearances"


def group49(i):
    if i.startswith("blend-beside-a-self-touching-edge-"):
        with (ROOT/"results/combined/outcomes.csv").open() as f:
            row, = (r for r in csv.DictReader(f) if r["id"]==i)
        return "Adjacent "+row["category"]
    assert i.startswith(("near-coincident-boxes-", "fillet-down-the-crease-wider-"))
    return "Box difference from upper face"


def group53(i):
    if i.startswith("chamfer-pipe-tee-junction-"):
        return "Tee chamfers"
    act, name = i.split("-", 1)
    assert act in ("fillet", "chamfer") and name.startswith(("surface-pair-matrix-", "analytic-pairs-"))
    return "Analytic " + act + "s"


def group54(i):
    if i.startswith("fillet-surface-pair-matrix-"):
        return "Matrix"
    assert i.startswith("fillet-analytic-pairs-off-axis-")
    with (HERE / "inventory.csv").open() as f:
        family, = [r["family"] for r in csv.DictReader(f) if r["id"] == i]
    return {"Joined solid edges": "Off-axis union",
            "Cut or nested solid edges": "Off-axis difference"}[family]


def group56(i):
    assert i.startswith("fillet-rides-a-") and "bowed-wall" not in i
    if "turned-wall" in i:
        return "Turned wall"
    return "Leaning tool" if "leaning" in i else "Straight tool"


# Stretched cylinders and cones share a generator. Freeze the cone subset.
STRETCHED_CONES = {
    "stretches-63121c17f5f879c9",
    "stretches-a9e752d6365410da",
    "stretches-b5d8278b95ec647e",
    "stretches-ba39bd4a7c68e2f8",
    "stretches-c5efb968d1054ef7",
}


def group61(i):
    if "-ring-ring-" in i:
        return "Perpendicular ring meridians"
    if i.startswith(("near-coincident-boxes-", "fillet-down-the-crease-wider-")):
        return "Lateral box cuts"
    assert i.startswith(("horn-tori-", "clear-inside-the-box-"))
    return "Two semicircles"


SPHEROIDS = {
    "spheroids-7f3ba94be87361ea": "Coincident spheroids",
    "spheroids-a1f2777e432df6d5": "Coincident spheroids",
    "spheroids-bd46f6929f7eb475": "Coincident spheroids",
    "spheroids-114a4a0af73bbe38": "Spheroid and box",
    "spheroids-2046dd0e32e52398": "Spheroid and box",
    "spheroids-4830992dd20b2515": "Spheroid and box",
    "spheroids-723265c918c3d1ef": "Spheroid and box",
    "spheroids-85628b412fc588c3": "Spheroid and box",
    "spheroids-a02fa00c033cfef6": "Spheroid and box",
    "spheroids-e9202b3a252471eb": "Spheroid and box",
    "spheroids-f5fd4aea28711c41": "Spheroid and box",
    "spheroids-20c82866f4b965c6": "Touching spheroids",
    "spheroids-5a968cd4b12e9baf": "Touching spheroids",
    "spheroids-5f0e40801915886f": "Touching spheroids",
    "spheroids-891a77f58e391810": "Touching spheroids",
    "spheroids-92099c67a7ecd567": "Touching spheroids",
    "spheroids-9c9d7aa34680c7b6": "Touching spheroids",
    "spheroids-c4edf3cdc7ea7b5d": "Touching spheroids",
    "spheroids-d49c9042c77e550b": "Touching spheroids",
}


def group66(i):
    if i.startswith("chamfer-spheroid-cap-rim-"):
        return "Cap chamfers"
    if "analytic-pairs-ring-ring" in i:
        return "Perpendicular rings"
    if i.startswith(("spheroids-", "horn-tori-")):
        return "Full turn Booleans"
    raise ValueError(i)


def group68(i):
    if i.startswith(("clear-inside-the-box-", "horn-tori-")):
        return "Closed circular trims"
    if i.startswith("fillet-corner-radius-equals-round-"):
        return "Rounded polygons"
    if i.startswith("shell-round-an-inside-corner-"):
        return "Shelled elbows"
    raise ValueError(i)


def group69(i):
    if i.startswith(("clear-inside-the-box-", "offset-past-holes-")):
        return "Bored plates"
    if i.startswith(("fillet-down-the-crease-wider-", "fillet-onto-an-earlier-round-turned-")):
        return "Successive rounds"
    if i.startswith(("tangent-to-axis-", "chamfer-analytic-pairs-ring-ring-")):
        return "Trimmed rings"
    raise ValueError(i)


def group70(i):
    if i.startswith("tangent-to-axis-"):
        return "Elliptical horns"
    with (HERE / "coverage/adjoining.csv").open() as f:
        row, = (r for r in csv.DictReader(f) if r["id"] == i)
    return "Trailing straights" if float(row["tail"]) else "Ending bends"


def group71(i):
    if i.startswith("delete-closing-"):
        return "Clipped ellipses"
    if i.startswith("fillet-post-hole-in-a-leaning-wall-"):
        return "Sunken holes"
    if i.startswith("fillet-post-sunk-into-a-leaning-wall-"):
        return "Sunken posts"
    raise ValueError(i)


def group72(i):
    if i.startswith("fillet-down-the-crease-by-a-leaning-wall-"):
        return "Slanted uprights"
    if i.startswith("fillet-down-the-crease-of-two-earlier-rounds-"):
        if i.endswith(("b3c04e4e8c4cf973","e167dba96f7dfff8","5c7e9fb3698516db")):
            return "Near equal uprights"
        return "Half radius uprights"
    raise ValueError(i)


def group74(i):
    with (HERE / "coverage/loft_profiles.csv").open() as f:
        n = int(next(r["edges"] for r in csv.DictReader(f) if r["id"]==i))
    return "Stadium lofts" if n==4 else "Short mixed lofts" if n<10 else "Long mixed lofts"


def group75(i):
    if i.startswith(("stretches-", "transform-limits-")):
        return "Oblique affine cones"
    if i.startswith("helices-") or i.startswith("thread-runout-m8-on-the-shank-"):
        return "Polygonal screws and shank"
    return "Trimmed threads on taper"


def group76(i):
    with (HERE / "coverage/shoulders.csv").open() as f:
        r = next(r for r in csv.DictReader(f) if r["id"]==i)
    if float(r["rho"])>=0.5:
        return "Hyperbolic shoulders"
    return "One or two elliptic corners" if int(r["corners"])<=2 else "Four or five elliptic corners"


QUADRATICS = {'conic-profiles-0c8878b6f2bdd764': 'Parabolic turns',
 'conic-profiles-2146618faeb2309e': 'Parabolic turns',
 'conic-profiles-29dd278e6e2df003': 'Parabolic prisms',
 'conic-profiles-601aaf688ff97461': 'Parabolic prisms',
 'conic-profiles-b4f7ded6ba30dafc': 'Parabolic turns',
 'conic-profiles-da112616233b385e': 'Parabolic prisms',
 'spline-prisms-low-degree-075c0c3cc32743fa': 'Periodic quadratic '
                                              'prisms',
 'spline-prisms-low-degree-acfee93cd1bf39d4': 'Periodic quadratic '
                                              'prisms',
 'spline-prisms-low-degree-dcd527f60b35350f': 'Periodic quadratic '
                                              'prisms'}


def group79(i):
    if i.startswith("part-"):
        return "Toothed bands"
    return ("Dense disc twist" if i in {
        "sweeps-twisted-15ca7d7c987644df", "sweeps-twisted-45d01cd83ce270d5",
        "sweeps-twisted-a158abdd2ac83a75", "sweeps-twisted-b9dd1be5123dbfad",
    } else "Moderate disc twist")


def group80(i):
    if i.startswith("part-gear-spur-"):
        return "External spur gears"
    if i.startswith(("part-gear-internal-","part-gears-meshing-")):
        return "Mating and internal teeth"
    assert i.startswith("paraboloid-tips-")
    return "One-sided parabolas"


STATIONS = {
    "lofts-smooth-004bc7d5e961a7e4": 5,
    "lofts-smooth-05bf3ae64ac5ee06": 3,
    "lofts-smooth-0cd65dda721caee2": 5,
    "lofts-smooth-18048a78a79c2814": 4,
    "lofts-smooth-1c689f736189ec5e": 5,
    "lofts-smooth-2827c0d93f3ab446": 5,
    "lofts-smooth-32da8b5665a861d6": 4,
    "lofts-smooth-3ce0d6f3f26e4427": 4,
    "lofts-smooth-4777ee7929a413f9": 5,
    "lofts-smooth-56e32bdb7b63e60a": 4,
    "lofts-smooth-75488ff7092ca35e": 5,
    "lofts-smooth-7592ff5c22a72263": 3,
    "lofts-smooth-7d080fa605be67fe": 5,
    "lofts-smooth-7d33b71d467006f8": 4,
    "lofts-smooth-806462139f304c38": 3,
    "lofts-smooth-8e662a3b4a616d69": 4,
    "lofts-smooth-8e760196365ad1bc": 4,
    "lofts-smooth-a6cefd27a64ed3b0": 4,
    "lofts-smooth-b77f2367b333f64d": 4,
    "lofts-smooth-bfb22734171bccca": 4,
    "lofts-smooth-cbeb17545e70f288": 4,
    "lofts-smooth-d37e21bd2202d601": 3,
    "lofts-smooth-ee5b680b31559233": 5,
    "lofts-smooth-f6be9e0065ebd187": 3,
}


def group81(i):
    return f"{STATIONS[i]} circular stations"


def group82(i):
    if i.startswith(("part-gear-helical-right-","sweeps-twisted-")):
        return "Positive transverse sweeps"
    if i.startswith(("part-gear-helical-left-","part-gears-meshing-")):
        return "Repeated teeth in displaced frames"
    assert i.startswith(("clear-inside-the-box-","chamfer-analytic-pairs-ring-ring-"))
    return "Ambiguous point classification"


# Split the public interval 2.5 <= setback/radius <= 3.5 into thirds.
SETBACKS = {
    "fillet-setbacks-0bd757e90a13da52": "Long circular setbacks",
    "fillet-setbacks-1545bd1ec9510620": "Short circular setbacks",
    "fillet-setbacks-172555cda73858dc": "Long circular setbacks",
    "fillet-setbacks-3c5c6cd5c7755159": "Long circular setbacks",
    "fillet-setbacks-5c95e454786fab13": "Long circular setbacks",
    "fillet-setbacks-67b52dcb672375b7": "Short circular setbacks",
    "fillet-setbacks-684613e34090be8a": "Long circular setbacks",
    "fillet-setbacks-71b7cca3029ea782": "Middle circular setbacks",
    "fillet-setbacks-80d58e2529c3ab05": "Long circular setbacks",
    "fillet-setbacks-83ba8e5053aca79c": "Short circular setbacks",
    "fillet-setbacks-8709c42662dd12ef": "Short circular setbacks",
    "fillet-setbacks-a948e0580e752277": "Long circular setbacks",
    "fillet-setbacks-aa9912a58d5e8ba2": "Long circular setbacks",
    "fillet-setbacks-b65298324db3801f": "Short circular setbacks",
    "fillet-setbacks-c78ec9580feb7723": "Middle circular setbacks",
    "fillet-setbacks-c96836dba24f63a8": "Middle circular setbacks",
    "fillet-setbacks-d77a94f0931def25": "Middle circular setbacks",
    "fillet-setbacks-dbadfa8d31cbda3f": "Short circular setbacks",
    "fillet-setbacks-fae5c5e30102f6fe": "Short circular setbacks",
    "fillet-setbacks-fd753f9e4af374f4": "Short circular setbacks",
}


UNEVEN = {
    "fillet-uneven-corners-015adea5441a06c2": "Largest round along X",
    "fillet-uneven-corners-0e986c8cb4b07df2": "Largest round along X",
    "fillet-uneven-corners-1c88c649d479d2f0": "Largest round along Z",
    "fillet-uneven-corners-3262e2c296234dd9": "Largest round along Z",
    "fillet-uneven-corners-44e3a1470b5f6d6b": "Largest round along Z",
    "fillet-uneven-corners-499a24e2a8864c4b": "Largest round along Y",
    "fillet-uneven-corners-4aff8497372797ce": "Largest round along Y",
    "fillet-uneven-corners-5b0e7c569de8383f": "Largest round along Y",
    "fillet-uneven-corners-9b5c422fd10ba651": "Largest round along X",
    "fillet-uneven-corners-9de26d3ebbca165b": "Largest round along Y",
    "fillet-uneven-corners-a17c4708ebe6f8f2": "Largest round along Y",
    "fillet-uneven-corners-ab64bd5e9bcc657a": "Largest round along Y",
    "fillet-uneven-corners-b0bd544355f8321a": "Largest round along Y",
    "fillet-uneven-corners-b76b9176989a7873": "Largest round along X",
    "fillet-uneven-corners-bee7dcf6994d4add": "Largest round along X",
    "fillet-uneven-corners-cd224ee68d0f61b0": "Largest round along X",
    "fillet-uneven-corners-d34e2e6c5f667247": "Largest round along X",
    "fillet-uneven-corners-e26ccf30be882c99": "Largest round along Y",
    "fillet-uneven-corners-ea945919cb3c6b8c": "Largest round along X",
    "fillet-uneven-corners-f32f5debac5f009a": "Largest round along Z",
}


CONTRAST = {
    "fillet-uneven-corners-015adea5441a06c2": "Small radius contrast",
    "fillet-uneven-corners-0e986c8cb4b07df2": "Medium radius contrast",
    "fillet-uneven-corners-44e3a1470b5f6d6b": "Medium radius contrast",
    "fillet-uneven-corners-499a24e2a8864c4b": "Medium radius contrast",
    "fillet-uneven-corners-4aff8497372797ce": "Small radius contrast",
    "fillet-uneven-corners-9b5c422fd10ba651": "Small radius contrast",
    "fillet-uneven-corners-9de26d3ebbca165b": "Large radius contrast",
    "fillet-uneven-corners-a17c4708ebe6f8f2": "Medium radius contrast",
    "fillet-uneven-corners-ab64bd5e9bcc657a": "Large radius contrast",
    "fillet-uneven-corners-b0bd544355f8321a": "Small radius contrast",
    "fillet-uneven-corners-b76b9176989a7873": "Medium radius contrast",
    "fillet-uneven-corners-cd224ee68d0f61b0": "Large radius contrast",
    "fillet-uneven-corners-d34e2e6c5f667247": "Large radius contrast",
    "fillet-uneven-corners-e26ccf30be882c99": "Large radius contrast",
    "fillet-uneven-corners-ea945919cb3c6b8c": "Small radius contrast",
    "fillet-uneven-corners-f32f5debac5f009a": "Large radius contrast",
}


SCALED = {
    "fillet-uneven-corners-015adea5441a06c2": "Small radius contrast",
    "fillet-uneven-corners-4aff8497372797ce": "Small radius contrast",
    "fillet-uneven-corners-a17c4708ebe6f8f2": "Medium radius contrast",
    "fillet-uneven-corners-ab64bd5e9bcc657a": "Large radius contrast",
    "fillet-uneven-corners-b0bd544355f8321a": "Small radius contrast",
    "fillet-uneven-corners-b76b9176989a7873": "Medium radius contrast",
    "fillet-uneven-corners-d34e2e6c5f667247": "Large radius contrast",
    "fillet-uneven-corners-e26ccf30be882c99": "Large radius contrast",
    "fillet-uneven-corners-ea945919cb3c6b8c": "Medium radius contrast",
}


GEOMETRY = {
    "round106": {r["id"]:r["family"] for r in csv.DictReader(
        (ROOT/"diagnostics/pole/selection.csv").read_text().splitlines())}.__getitem__,
    "round105": {r["id"]:r["family"] for r in csv.DictReader(
        (ROOT/"diagnostics/extended/feet.csv").read_text().splitlines())}.__getitem__,
    "round104": {r["id"]:r["family"] for r in csv.DictReader(
        (ROOT/"diagnostics/extended/selection.csv").read_text().splitlines())}.__getitem__,
    "round103": {r["id"]:r["family"] for r in csv.DictReader(
        (ROOT/"diagnostics/drive/selection.csv").read_text().splitlines())}.__getitem__,
    "round102": {r["id"]:r["family"] for r in csv.DictReader(
        (ROOT/"diagnostics/placements/selection.csv").read_text().splitlines())}.__getitem__,
    "round101": {r["id"]:r["family"] for r in csv.DictReader(
        (ROOT/"diagnostics/mitres/selection.csv").read_text().splitlines())}.__getitem__,
    "round100": {r["id"]:r["family"] for r in csv.DictReader(
        (ROOT/"diagnostics/chord/selection.csv").read_text().splitlines())}.__getitem__,
    "round99": {r["id"]:r["family"] for r in csv.DictReader(
        (ROOT/"diagnostics/ridge/local.csv").read_text().splitlines())}.__getitem__,
    "round98": {r["id"]:r["family"] for r in csv.DictReader(
        (ROOT/"diagnostics/ridge/selection.csv").read_text().splitlines())}.__getitem__,
    "round97": {
        **{r["id"]:r["family"] for r in csv.DictReader(
            (ROOT/"diagnostics/projected/axes.csv").read_text().splitlines())
           if r["family"]!="Tilted axes"},
        **{"spline-prisms-"+key:"Reversed union" for key in
           ("5047af56fefb81d4","81015a3ee623fd46","d05aa952b1148e2b")},
    }.__getitem__,
    "round96": {r["id"]:r["family"] for r in csv.DictReader(
        (ROOT/"diagnostics/projected/axes.csv").read_text().splitlines())}.__getitem__,
    "round95": {
        "chamfer-spline-walls-at-a-sharp-corner-1d501084ad2fc2a3":"Boss chamfer",
        "chamfer-spline-walls-at-a-sharp-corner-53dcdc85d10c1913":"Boss chamfer",
        "chamfer-spline-walls-at-a-sharp-corner-96fa6f4ed865d1d1":"Boss chamfer",
        "chamfer-spline-walls-at-a-sharp-corner-9f22b43562e0b944":"Boss chamfer",
        "fillet-spline-walls-at-a-sharp-corner-02e28bf53e203248":"Pocket fillet",
        "fillet-spline-walls-at-a-sharp-corner-19f5ce3efb5e0466":"Boss fillet",
        "fillet-spline-walls-at-a-sharp-corner-25ebe5f585549574":"Pocket fillet",
        "fillet-spline-walls-at-a-sharp-corner-56a2203ef7e486ee":"Boss fillet",
        "fillet-spline-walls-at-a-sharp-corner-5a64f35ace3b1903":"Boss fillet",
        "fillet-spline-walls-at-a-sharp-corner-6ff731905075bad2":"Pocket fillet",
        "fillet-spline-walls-at-a-sharp-corner-826ce930303bd4eb":"Pocket fillet",
        "fillet-spline-walls-at-a-sharp-corner-c90d902da16b1246":"Boss fillet",
    }.__getitem__,
    "round94": {
        "fillet-spline-against-spline-22ba08dcf80f7e11":"Reentrant seam",
        "fillet-spline-against-spline-544ba30762aee066":"Convex seam",
        "fillet-spline-against-spline-5e8497cb9be162af":"Reentrant seam",
        "fillet-spline-against-spline-9eccb2877c1a8a42":"Convex seam",
        "fillet-spline-against-spline-aebfefce405efa58":"Reentrant seam",
        "fillet-spline-against-spline-fb89938152bf8bf7":"Convex seam",
        "fillet-spline-prism-rim-326582ca117a231d":"Upper perimeter",
        "fillet-spline-prism-rim-627de202b66d6be6":"Upper perimeter",
        "fillet-spline-prism-rim-65dd14df47a944cf":"Upper perimeter",
    }.__getitem__,
    "round93": {r["id"]:r["family"] for r in csv.DictReader(
        (ROOT/"diagnostics/projected/screen.csv").read_text().splitlines())}.__getitem__,
    "round92": {
        "spline-prisms-1d012f1188527c07":"Eight spans",
        "spline-prisms-35efd02c68275321":"Twelve spans",
        "spline-prisms-48d38421daa701f0":"Ten spans",
        "spline-prisms-5047af56fefb81d4":"Ten spans",
        "spline-prisms-94a1e287fc7ba0f2":"Twelve spans",
        "spline-prisms-9f34d9caa27bd450":"Ten spans",
        "spline-prisms-9fea3867f70b8dac":"Eight spans",
        "spline-prisms-ec5dbebfbc94c030":"Eight spans",
        "spline-prisms-f9531df2be22fc11":"Twelve spans",
    }.__getitem__,
    "round91": {
        "chamfer-two-elliptic-drum-aad87f16f17f5c2a":"Top named",
        "chamfer-two-elliptic-drum-4206e4eaf8d29ef5":"Wall named",
        "chamfer-two-elliptic-drum-25dab62bd6d3e8e5":"Wall named",
        "chamfer-two-elliptic-drum-c07739b595f4c95c":"Wall named",
        "fillet-uneven-corners-4aff8497372797ce":"Unit slope corners",
        "fillet-uneven-corners-a17c4708ebe6f8f2":"Unit slope corners",
        "fillet-uneven-corners-ea945919cb3c6b8c":"Unit slope corners",
        "chamfer-two-elliptic-drum-b3fd3cf4ae4230be":"Top named",
        "chamfer-two-elliptic-drum-8935a74d20294572":"Top named",
        "chamfer-two-elliptic-drum-6591b873e12f5667":"Top named",
        "chamfer-two-elliptic-drum-0cb63644641591ae":"Wall named",
        "chamfer-two-elliptic-drum-8159f28835e58529":"Wall named",
        "chamfer-two-elliptic-drum-db26745d51715700":"Wall named",
    }.__getitem__,
    "round90": lambda i: i.rsplit("-",1)[0],
    "round89": {
        "fixture-sew-ball-3fc2af95450d7288": "Curved face sets",
        "fixture-sew-cone-f5fc1b1a96ce1b55": "Curved face sets",
        "fixture-sew-lens-3c8748df63ca1261": "Curved face sets",
        "part-gear-helical-left-30-150ec6914b8b5c6a": "Long helical builds",
        "part-gear-helical-right-15-f737dd03aff75558": "Long helical builds",
        "part-gears-meshing-equal-91c29246e1f6e7f7": "Expensive Booleans",
        "part-gears-meshing-pinion-and-wheel-8b7a1d2f01630c05": "Expensive Booleans",
        "sweeps-twisted-45d01cd83ce270d5": "Expensive Booleans",
        "sweeps-twisted-b9dd1be5123dbfad": "Long helical builds",
    }.__getitem__,
    "round88": {
        "sewing-e546658408185bad": "Many-sided caps",
        "sewing-c5e6c75a7abe9137": "Many-sided caps",
        "sewing-aef49c6cbc983ceb": "Many-sided caps",
        "sewing-b994ba0750e41645": "Many-sided caps",
        "sewing-2cdefd653e3fd581": "Many-sided caps",
        "sewing-39358766063961ed": "Many-sided caps",
        "sewing-f63321206648a06d": "Many-sided caps",
        "sewing-75f32cb5b87f4715": "Many-sided caps",
        "sewing-578a27dfb95bf9bb": "Many-sided caps",
        "sewing-2b0af7b14be135ad": "Many-sided caps",
        "sewing-1b4ed5ec2991eabf": "Many-sided caps",
        "sewing-e46e627b1dea4e85": "Many-sided caps",
        "sewing-57a231ab3b025a25": "Quadrilateral caps",
        "sewing-0c740abaaaaa1c4d": "Quadrilateral caps",
        "sewing-633e0a07e59dba1d": "Quadrilateral caps",
        "sewing-939d48d1bb042a35": "Quadrilateral caps",
        "sewing-e83deaa114ed88cd": "Quadrilateral caps",
        "sewing-ac7e0d9f43235c69": "Quadrilateral caps",
        "sewing-dd6bb31aaed9e687": "Quadrilateral caps",
        "sewing-5e68ebbce711a20d": "Quadrilateral caps",
        "sewing-2564fd6a51637219": "Triangular caps",
        "sewing-4259b5ebd7a72283": "Triangular caps",
        "sewing-d783bf4ceda7e8f5": "Triangular caps",
        "sewing-a75146949b3f49c5": "Triangular caps",
    }.__getitem__,
    "round87": SCALED.__getitem__,
    "round86": CONTRAST.__getitem__,
    "round85": CONTRAST.__getitem__,
    "round84": UNEVEN.__getitem__,
    "round83": SETBACKS.__getitem__,
    "round82": group82,
    "round81": group81,
    "round80": group80,
    "round79": group79,
    "round78": lambda i: i.rsplit("-",1)[0],
    "round77": QUADRATICS.__getitem__,
    "round76": group76,
    "round75": group75,
    "round74": group74,
    "round73": group41,
    "round72": group72,
    "round71": group71,
    "round70": group70,
    "round69": group69,
    "round68": group68,
    "round67": lambda i: i.rsplit("-", 1)[0],
    "round66": group66,
    "round65": lambda i: "Cap fillets" if i.startswith("fillet-") else SPHEROIDS[i],
    "round64": lambda i: i.rsplit("-", 1)[0],
    "round63": lambda i: i.rsplit("-", 1)[0],
    "round62": SPHEROIDS.__getitem__,
    "round61": group61,
    "round60": lambda i: "Perpendicular rings" if "-ring-ring-" in i else i.rsplit("-", 1)[0],
    "round59": lambda i: ("Near-similarity cylinders" if i.startswith("transform-limits-")
                          else "Stretched cones" if i in STRETCHED_CONES else "Stretched cylinders"),
    "round58": lambda i: i.rsplit("-", 1)[0],
    "round57": lambda i: i.split("-", 1)[1].rsplit("-", 1)[0],
    "round56": group56,
    "round55": lambda i: i.rsplit("-", 1)[0],
    "round54": group54,
    "round53": group53,
    "round52": lambda i: i.rsplit("-",1)[0],
    "round51": lambda i: i.rsplit("-",1)[0],
    "round50": lambda i: i.rsplit("-",1)[0],
    "round49": group49,
    "round48": group48,
    "round47": group47,
    "round46": group46,
    "round45": group45,
    "round44": group44,
    "round43": group43,
    "round42": group42,
    "round41": group41,
    "round40": group40,
    "round39": lambda i: i.rsplit("-", 1)[0],
    "round38": group38,
    "round37": group37,
    "round36": group36,
    "round26": group26, "round27": group27, "round28": group28,
    "round29": group29, "round31": group31, "round32": group32,
    "round33": group33, "round34": group34, "round35": group35,
}


def plan(pilot="rims"):
    with (HERE / "inventory.csv").open() as f:
        rows = list(csv.DictReader(f))
    if pilot == "extend68":
        chosen, _ = plan("round68")
        with (HERE/"coverage/round68/outcomes.csv").open() as f:
            proven = {r["id"] for r in csv.DictReader(f)
                      if (r["outcome"], r["result"]) == ("pass", "1e-7")}
        sample = {i for i in chosen if group68(i) == "Rounded polygons"}
        assert len(sample) == 3 and sample <= proven
        with (HERE/"coverage/extend44/outcomes.csv").open() as f:
            remaining = {r["id"] for r in csv.DictReader(f) if r["outcome"] == "fail"
                         and r["id"].startswith("fillet-corner-radius-equals-round-")} - sample
        i, = remaining
        return {i: group68(i)}, {}
    if pilot == "extend67":
        # Apple failures outside the historical unsupported inventory.
        with (HERE/"coverage/round67/outcomes.csv").open() as f:
            sample = {r["id"] for r in csv.DictReader(f)
                      if r["id"].startswith("lemons-and-apples-") and r["result"] == "1e-7"}
        assert len(sample) == 3 and sample <= plan("round67")[0].keys()
        with (HERE/"coverage/round27/outcomes.csv").open() as f:
            sample.update(r["id"] for r in csv.DictReader(f) if r["result"] == "1e-7"
                          and r["id"].startswith("lemons-and-apples-"))
        with (ROOT/"results/combined/outcomes.csv").open() as f:
            ids = {r["id"]: "lemons-and-apples" for r in csv.DictReader(f)
                   if r["id"].startswith("lemons-and-apples-") and r["outcome"] == "fail"
                   and r["id"] not in sample}
        assert len(ids) == 4
        return ids, {}
    if pilot == "extend44":
        chosen,_ = plan("round44")
        with (HERE/"coverage/round44/outcomes.csv").open() as f:
            proven = {r["id"] for r in csv.DictReader(f)
                      if (r["outcome"],r["result"]) == ("pass","1e-7")}
        if proven != set(chosen):
            raise ValueError("need three strict triples")
        with (ROOT/"results/combined/outcomes.csv").open() as f:
            ids = {r["id"]: group44(r["id"]) for r in csv.DictReader(f)
                   if r["id"] not in proven and r["outcome"] in ("refused","fail","unsupported")
                   and r["id"].startswith(("fillet-corner-radius-equals-round-",
                                           "fillet-top-loop-with-tight-corners-"))}
        if Counter(ids.values()) != {"Near-equal polygon rims": 5, "Tight top loops": 1}:
            raise ValueError("changed rim expansion")
        return ids, {}
    if pilot == "extend19circles":
        # The circular half of curved_equal_lofts spans two pilot rounds.
        prefix = "lofts-equal-curved-sections-"
        proven = set()
        for stage in ("round9", "round19"):
            with (HERE / "coverage" / stage / "outcomes.csv").open() as f:
                proven.update(r["id"] for r in csv.DictReader(f)
                              if r["id"].startswith(prefix) and
                              (r["outcome"],r["result"]) == ("pass","1e-7"))
        if proven != {prefix+x for x in ("e06d04c874ee4429","0c92300cb2b7c11a","900c8cbe54f4d616")}:
            raise ValueError("need three strict circular through-lofts")
        i = prefix+"27f7b0fe01e96c29"
        row, = (r for r in rows if r["id"]==i)
        if row["family"]!="Lofts" or row["baseline"]!="unsupported":
            raise ValueError("unexpected loft inventory")
        return {i: row["family"]}, {}
    if pilot in EXPANSIONS:
        batch = EXPANSIONS[pilot]
        samples, _ = plan(batch)
        folder = HERE / ("coverage" if batch in ROUNDS else "") / batch
        with (folder / "outcomes.csv").open() as f:
            wins = Counter(samples[r["id"]] for r in csv.DictReader(f)
                           if (r["outcome"], r["result"]) == ("pass", "1e-7"))
        previous = set(samples)
        if batch in ("round93","round96","round97","round99","round105","round106"):
            with (folder/"live.csv").open() as f:
                live = {r["id"] for r in csv.DictReader(f)
                        if (r["outcome"],r["result"])==("pass","1e-7")}
            groups = {g for g,n in wins.items() if n==3
                      and all(i in live for i,h in samples.items() if h==g)}
            if batch in ("round96","round97"):
                assert groups=={"Tilted axes" if batch=="round96" else "Counterclockwise"}
                screen="projected/axes.csv"
            elif batch=="round106":
                assert "Pole interval" in groups
                screen="pole/selection.csv"
            elif batch=="round105":
                assert groups - {"Raised fillet"}=={"Equal setback","Ordered setback"}
                screen="extended/feet.csv"
            elif batch=="round99":
                assert groups=={"Named roof chain","Sloped rim"}
                screen="ridge/local.csv"
            else:
                assert groups=={"Few continuations"}
                screen="projected/screen.csv"
            with (ROOT/"diagnostics"/screen).open() as f:
                ids = {r["id"]:r["family"] for r in csv.DictReader(f)
                       if r["phase"]=="expand" and r["family"] in groups}
            assert len(ids)==BATCHES[pilot][1] and previous.isdisjoint(ids)
            return ids, {}
        if batch=="round91":
            assert wins["Top named"]==wins["Wall named"]==3
            drums = {r["id"]:GEOMETRY[batch](r["id"]) for r in rows
                     if r["id"].startswith("chamfer-two-elliptic-drum-")
                     and r["baseline"]=="unsupported" and r["id"] not in previous}
            assert Counter(drums.values())=={"Top named":1,"Wall named":3}
            return drums, {}
        if batch == "round51":
            # The four equal circular sections already passed before
            # this trial of the other four, which are elliptical.
            circles = set()
            for prior in ("round9", "round19", "extend19circles"):
                with (HERE / "coverage" / prior / "outcomes.csv").open() as f:
                    circles.update(r["id"] for r in csv.DictReader(f)
                                   if r["id"].startswith("lofts-equal-curved-sections-")
                                   and (r["outcome"],r["result"])==("pass","1e-7"))
            assert len(circles)==4 and circles.isdisjoint(previous)
            previous.update(circles)
        if batch == "round33":
            # Two lone ledges already passed in contacts and extend5.
            previous.update({"fillet-rim-onto-a-lone-eave-0913d0c2098ad6d1",
                             "fillet-rim-onto-a-lone-eave-ba27f41126d2c100"})
        if batch in ROUNDS[6:] and batch not in SUBGROUPS | {"round9", "round19", "round22", "round29", "round34", "round42", "round49"}:
            if batch in ("round7", "round8"):
                previous.update(plan("sections")[0])
            if batch in ("round14", "round18"):
                previous.update(plan("round4")[0])
            if batch == "round10":
                previous.update(plan("round3")[0])
            # Only the specific constructions sampled here share a reduction.
            prefixes = {i.rsplit("-", 1)[0] for i in samples}
            # Mixed sharp chains span three groups. The recessed form
            # reuses the sharp mouth proved in round 11.
            count = {"round12": 2, "round15": 2, "round18": 4, "round33": 2, "round45": 1, "round46": 2}.get(batch, 3)
            if len(prefixes) != count or sorted(wins.values()) != [3, 3, 3]:
                raise ValueError("need three strict triples")
            rows = [r for r in rows if r["id"].rsplit("-", 1)[0] in prefixes]
        if batch in SUBGROUPS:
            with (HERE / "coverage/subgroups.csv").open() as f:
                members = {(r["id"], r["family"]) for r in csv.DictReader(f)
                           if r["batch"] == batch}
            rows = [r for r in rows if (r["id"], r["family"]) in members]
            if batch in ("round28","round38"):
                assert all(r["family"] == "Path sweeps" for r in rows)
        if batch == "round49":
            assert wins["Adjacent fillets"] == wins["Adjacent chamfers"] == 3
            rows = [r for r in rows if r["id"].startswith("blend-beside-a-self-touching-edge-")]
        if batch == "round46":
            # The two near-equal box limits passed in round 24 and extend24.
            rows = [r for r in rows if r["id"].startswith("fillet-crossing-an-earlier-round-tight-")]
        if batch == "round42":
            rows = [r for r in rows if r["id"].startswith("part-nut-")]
        if batch == "round34":
            rows = [r for r in rows if r["id"].startswith((
                "fillet-crowned-bar-on-a-hub-in-one-call-", "fillet-crowned-bar-side-rounds-wider-"))]
        if batch == "round29":
            assert wins["Drafted walls"] == wins["Tilted floors"] == 3
            rows = [r for r in rows if r["id"].startswith((
                "fillet-drafted-box-rims-at-the-corner-radius-",
                "fillet-tilted-floor-rim-at-the-corner-radius-"))]
            assert all(r["family"] == "Cut or nested solid edges" for r in rows)
        if batch == "round22":
            rows = [r for r in rows if r["id"].startswith("fillet-onto-an-earlier-round-turned-")
                    and r["family"] == "Turned rim edits"]
        if batch == "round19":
            rows = [r for r in rows if r["id"].startswith("sweeps-within-a-bend-")]
        if batch == "round9":
            # One generator with a cylindrical or tapered wall, before or
            # after the root arc closes. Exclude the earlier cylinder pilot.
            previous.update(plan("round3")[0])
            prefixes = {"offset-cone-roots", "offset-root-rounds",
                        "offset-cone-roots-past", "offset-root-rounds-past",
                        "fillet-pocket-floor-loop-sharp"}
            rows = [r for r in rows if r["id"].rsplit("-", 1)[0] in prefixes]
        if batch == "contacts":
            previous.update(plan("round5")[0])
        with (ROOT / "results/combined/outcomes.csv").open() as f:
            gaps = {r["id"] for r in csv.DictReader(f)
                    if r["outcome"] == "unsupported" or
                    (batch == "round45" and r["outcome"] == "fail" and
                     r["id"].startswith("fillet-chains-tight-")) or
                    (batch == "round25" and r["outcome"] == "refused" and
                     r["id"].startswith("fillet-plate-all-edges-at-half-thickness-"))}

        def qualified(row):
            # Apply exactly the grouping used to select the pilot triple.
            key = GEOMETRY[batch](row["id"]) if batch in GEOMETRY else row["family"]
            return wins[key] == 3

        ids = {r["id"]: r["family"] for r in rows
               if r["id"] not in previous and r["id"] in gaps and qualified(r)}
        if len(ids) != BATCHES[pilot][1]:
            raise ValueError("changed family membership or baseline")
        return ids, {}
    if pilot == "contacts":
        with (HERE / "contacts/selection.csv").open() as f:
            ids = {r["id"]: r["family"] for r in csv.DictReader(f)}
        with (ROOT / "results/combined/outcomes.csv").open() as f:
            gaps = {r["id"] for r in csv.DictReader(f) if r["outcome"] == "unsupported"}
        groups = ("Joined solid edges", "Partial or successive edge sets", "Affine transforms")
        if (Counter(ids.values()) != dict.fromkeys(groups, 3)
                or not ids.keys() <= gaps
                or {r["id"]: r["family"] for r in rows if r["id"] in ids} != ids):
            raise ValueError("invalid contacts sample")
        return ids, {}
    if pilot in ROUNDS:
        with (HERE / "coverage/selection.csv").open() as f:
            chosen = [r for r in csv.DictReader(f) if r["batch"] == pilot]
        ids = {r["id"]: r["family"] for r in chosen}
        if pilot in GEOMETRY:
            group = GEOMETRY[pilot]
            with (ROOT / "results/combined/outcomes.csv").open() as f:
                rows = [dict(id=r["id"], family=group(r["id"])) for r in csv.DictReader(f)
                        if r["id"] in ids and r["outcome"] in ("unsupported","refused","fail")]
        if (len(chosen) != 9 or sorted(Counter(ids.values()).values()) != [3, 3, 3]
                or {r["id"]: r["family"] for r in rows if r["id"] in ids} != ids):
            raise ValueError("need nine distinct cases from three families")
        return ids, {}
    if pilot == "deletions":
        ids = {r["id"]: r["family"] for r in rows
               if r["family"] == "Face deletion and healing" and not r["sample"]}
        if len(ids) != 75:
            raise ValueError("expected 75 remaining deletions")
        return ids, {}
    sizes = Counter(r["family"] for r in rows if r["baseline"] == "unsupported")
    if pilot == "healing":
        groups = ("Face deletion and healing", "Height fields", "Path sweeps")
    elif pilot == "sections":
        groups = dict(sizes.most_common(9)[6:])
    else:
        groups = dict(sizes.most_common(6)[3:])
        groups["STEP solid import"] = sum(
            r["family"] == "STEP solid import" for r in rows
        )
    sample = {
        r["id"]: r["family"] for r in rows if r["family"] in groups and r["sample"]
    }
    if Counter(sample.values()) != dict.fromkeys(groups, 3):
        raise ValueError("need three frozen samples per group")
    if pilot == "healing":
        return sample, {}  # No automatic expansion, even after three passes.
    return sample, {
        r["id"]: r["family"]
        for r in rows
        if r["family"] in groups and not r["sample"] and r["baseline"] == "unsupported"
    }


def trial(folder, ids, mode, pilot, jobs=1):
    if jobs<1:
        raise ValueError("need a positive job count")
    if jobs>1 and len(ids)>1:
        # Each judge receives disjoint IDs and creates its own receipt.
        keys=sorted(ids)
        count=min(jobs,len(ids))
        chunks=[{i:ids[i] for i in keys[k::count]} for k in range(count)]
        with ThreadPoolExecutor(count) as pool:
            tasks=[pool.submit(trial,folder,chunk,mode,pilot) for chunk in chunks]
            result={i:v for task in tasks for i,v in task.result().items()}
        if result.keys()!=ids.keys():
            raise ValueError("parallel judge coverage differs")
        return result
    compiler = Path(
        os.environ.get("PARTUP", ROOT.parent / "partup/target/release/partup")
    ).resolve()
    env = dict(
        os.environ,
        PARTDOWN_SUITE_MODE=mode,
        PARTDOWN_CASES=str(folder / "cases"),
        PARTDOWN_TIMEOUT="60",
        PARTUP=str(compiler),
    )
    pilot = EXPANSIONS.get(pilot, pilot)
    if pilot in ("round19", "round20", "round21", "round28", "round30", "round38", "round47", "round51", "round58", "round62", "round63", "round64", "round65", "round66", "round67", "round68", "round69", "round70", "round71", "round72", "round73", "round74", "round76", "round79", "round80", "round81", "round82", "round83", "round89", "round90", "round98", "round99", "round103", "round104"):
        env["PARTDOWN_HEALING_TRIAL"] = "1"
        env["PARTDOWN_SECTIONS_TRIAL"] = "1"
    if pilot in ("round59", "round75"):
        env["PARTDOWN_CONTACTS_TRIAL"] = "1"
    if pilot == "round10":
        pilot = "round3"  # same capability set, including fillet_radii
    if pilot in ("round7", "round8", "round9"):
        pilot = "sections"
    if pilot in ROUNDS:
        env["PARTDOWN_COVERAGE_TRIAL"] = pilot
    elif pilot == "contacts":
        env["PARTDOWN_CONTACTS_TRIAL"] = "1"
    elif pilot in ("healing", "deletions"):
        env["PARTDOWN_HEALING_TRIAL"] = "1"
    elif pilot == "sections":
        env["PARTDOWN_SECTIONS_TRIAL"] = "1"
    elif mode == "record":
        env["PARTDOWN_FAMILY_PILOT"] = "rims"
    arg = (
        str(compiler)
        if mode == "record"
        else json.dumps([str(ADAPTER.with_name("partup-driver"))])
    )
    result = batch(sorted(ids), env, arg, "3.1.1", folder)
    print(mode, Counter((ids[k], v[1]) for k, v in result.items()), flush=True)
    return result


def run(folder, replay_only=False, pilot="rims",jobs=1):
    if not __debug__ or any(
        os.getenv(k)
        for k in (
            "PARTDOWN_OCCT_POINTS",
            "PARTUP_POINT_EDGES",
            "PARTDOWN_FAMILY_PILOT",
            "PARTDOWN_SECTIONS_TRIAL",
            "PARTDOWN_HEALING_TRIAL",
            "PARTDOWN_CONTACTS_TRIAL",
            "PARTDOWN_COVERAGE_TRIAL",
        )
    ):
        raise ValueError("need native defaults")
    folder = folder.resolve()
    if not replay_only:
        folder.mkdir()
    ids, rest = plan(pilot)
    items = inventory(ROOT / "suite")
    if replay_only:
        with (folder / "outcomes.csv").open(newline="") as src:
            rows = {
                r["id"]: (r["outcome"], r["result"], r["reason"])
                for r in csv.DictReader(src)
            }
    else:
        rows = trial(folder, ids, "record", pilot,jobs)
    wins = Counter(
        ids[k] for k, v in rows.items() if k in ids and v[:2] == ("pass", "1e-7")
    )
    extra = {i: g for i, g in rest.items() if wins[g] == 3}
    if extra and not replay_only:
        rows.update(trial(folder, extra, "record", pilot,jobs))
    if (
        rows.keys() != set(ids) | set(extra)
        or {p.name for p in (folder / "cases").iterdir()} != rows.keys()
    ):
        raise ValueError("wrong pilot selection")
    if not replay_only:
        write(folder, items, rows)
        (folder/"outcomes.csv").rename(folder/"live.csv")
    replay = trial(folder, ids | extra, "replay", pilot,jobs)
    if {k: v[:2] for k, v in rows.items()} != {k: v[:2] for k, v in replay.items()}:
        raise ValueError("replay differs")
    if not replay_only:
        write(folder, items, replay)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--pilot", choices=["rims", "sections", "healing", "deletions", "contacts", *ROUNDS, *EXPANSIONS], default="rims")
    parser.add_argument("--jobs",type=int,default=1,help="parallel independent judge batches")
    parser.add_argument("--replay-only", action="store_true")
    run(**vars(parser.parse_args()))
