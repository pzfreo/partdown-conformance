"""Catalogue analytic and spline supports of unresolved public solid inputs."""
from collections import Counter
import csv
import json
from math import hypot
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[2]
nist = root/"upstream/nist"


def identity(path):
    h = 0xcbf29ce484222325
    for byte in ("step-nist@1|"+path).encode():
        h = ((h^byte)*0x100000001b3)%2**64
    return f"step-nist-{h:016x}"


def refs(entity):
    return re.findall(r"#(\d+)",entity)


def inventory(text):
    data = dict(re.findall(r"#(\d+)\s*=\s*([^;]+);",text.replace("\n","").replace("\r","")))
    stats = Counter()
    axes = set()
    for entity in data.values():
        if not entity.startswith("ADVANCED_FACE("):
            continue
        surface = data[refs(entity)[-1]]
        if "B_SPLINE_SURFACE" in surface:
            stats["spline"] += 1
            continue
        kind = surface.split("(")[0]
        stats[kind] += 1
        if kind=="CYLINDRICAL_SURFACE":
            frame, = refs(surface)
            normal = refs(data[frame])[1]
            v = [float(s) for s in data[normal].split("(")[-1].split(")")[0].split(",")]
            # Unsigned printed direction, used only for grouping work.
            vector = tuple(round(x/hypot(*v),8) for x in v)
            axes.add(min(vector,tuple(-x for x in vector)))
    keys = ["PLANE","CYLINDRICAL_SURFACE","CONICAL_SURFACE","TOROIDAL_SURFACE",
            "SPHERICAL_SURFACE","spline"]
    assert not stats.keys()-set(keys), stats
    return [sum(stats.values()),len(axes),*[stats[k] for k in keys]]


if __name__=="__main__":
    w = csv.writer(sys.stdout,lineterminator="\n")
    w.writerow(["id","source","faces","cylinder_directions","planes","cylinders",
                "cones","tori","spheres","splines"])
    for path in sorted(json.loads((nist/"validation.json").read_text())):
        if "tc_09" in path or "tc_11" in path or "-tg." in path:
            continue
        w.writerow([identity(path),path,*inventory((nist/path).read_text())])
