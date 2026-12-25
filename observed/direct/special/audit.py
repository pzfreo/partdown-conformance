"""Audit specialized request coverage against the actual archived edit programs."""
from collections import Counter
import csv
import json
from math import dist
from pathlib import Path
import re
import sys

DIRECT = Path(__file__).resolve().parents[1]
ROOT = DIRECT.parents[1]
POINT = r"\[([\d.-]+),([\d.-]+)\]"


def rows(file):
    with file.open(newline="") as stream:
        return list(csv.DictReader(stream))


def edits(folder):
    steps = json.loads((folder/"index.json").read_text())["steps"]
    return {(s["op"],s["request"]): folder/s["file"] for s in steps if "file" in s}


def profile(op, text):
    if op == "fillet_conic":
        pairs = re.findall(r"ellipse\(([\d.]+),([\d.]+),", text)
        assert pairs and all(float(a)!=float(b) for a,b in pairs)
        return "unequal ellipse diameters", " ".join(a+"/"+b for a,b in pairs)
    assert op == "fillet_variable" and "loft([plan0,plan1])" in text
    radii = []
    for plan in text.split("  sketch ")[1:]:
        # The final arc is the corner. Its chord spans a right angle.
        arcs = re.findall(r"path\("+POINT+r",arc\("+POINT+r",through:"+POINT,plan)
        x,y,u,v,a,b = map(float, arcs[-1])
        r = dist((x,y),(u,v))/2**0.5
        assert abs(dist((x,y),(a,b))-r*(2-2**0.5)**0.5) < 1e-10
        radii.append(r)
    lo,hi = radii
    assert lo!=hi
    return "different end radii", f"{lo:.12g}/{hi:.12g}"


def main():
    catalog = {(r["id"],r["request"]): r for r in rows(DIRECT/"catalog/variants.csv")}
    counts = Counter()
    report = csv.writer(sys.stdout,lineterminator="\n")
    report.writerow(["id","request","reason","dimensions_mm","program"])
    for row in rows(ROOT/"observed/families/coverage/cases.csv"):
        case = row["id"]
        folder = (ROOT/row["isolated_index"]).parent if row["isolated"]=="pass" else ROOT/"suite/cases"/case
        original = edits(folder)
        for op in sorted({op for op,key in original if op.startswith(("fillet_","chamfer_","offset_"))}):
            calls = {key:path for (name,key),path in original.items() if name==op}
            command = op.split("_")[0]
            variant = catalog.get((case,op))
            if variant:
                assert variant["command"]==command
                trial = edits(DIRECT/variant["directory"])
                actual = {key for name,key in trial if name==op}
                assert actual and actual<=calls.keys()
                if variant["result"]=="1e-7":
                    assert actual==calls.keys()
                counts[op,variant["result"]] += 1
                continue
            absent = [p for p in calls.values() if not re.search(r"= "+command+r"\(",p.read_text())]
            counts[op,"needs evidence" if absent else "original"] += 1
            for file in absent:
                report.writerow([case,op,*profile(op,file.read_text()),file.relative_to(ROOT)])
    print(counts,file=sys.stderr)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
