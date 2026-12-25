"""Reconstruct original and moved drum requests without running the judge."""
import json
from math import radians, tan
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from rims import plan, GEOMETRY
from protocol import digest
import worker
from families.drum import audit, render


def check(folder,row,named):
    record = json.loads((folder/"index.json").read_text())
    assert record["case"]==row["id"]
    audit(record,folder)
    steps = record["steps"]
    assert len(steps)>=4 and all(s in steps[:4] for s in steps[4:])
    act = row["feature"]
    named_top = act["points"][1][2]==8
    assert named==("Top named" if named_top else "Wall named")
    top,side = act["size"],act["radii"][0]
    if not named_top:
        top,side = side,top
    errors = []
    for i,(p,f) in enumerate([(row["stock"],act),(row["moved"],row["placed"])]):
        request = dict(op="direct",a=p,action=f["act"],points=f["points"],
                       values=[f["size"],*f["radii"]])
        for step,q in zip(steps[2*i:2*i+2],[p,request]):
            assert step["request"]==digest(q)
            text = (folder/step["file"]).read_text()
            assert render(q)==text
        height, = re.findall(r"extrude\(base,([^)]+)\)",text)
        (wall,angle), = re.findall(r"extrude\(rim,([^,]+),draft:([^ ]+) deg\)",text)
        errors.extend((abs(float(height)+side-8),abs(float(wall)-side),
                       abs(float(wall)*tan(radians(float(angle)))-top)))
    assert max(errors)<1e-12
    return max(errors)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    inputs = {r["id"]:r for r in map(json.loads,sys.stdin)}
    assert len(inputs)==10
    groups = plan("round91")[0]
    folders = [p for arg in sys.argv[1:] for p in
               (Path(arg)/"cases").glob("chamfer-two-elliptic-drum-*")]
    selected = {p.name for p in folders}
    assert len(folders)==len(selected) and (selected==inputs.keys() & groups.keys() or selected==inputs.keys())
    groups = {i:GEOMETRY["round91"](i) for i in selected}
    print(len(folders),"drums, two poses each. Maximum setback error in mm",
          max(check(p,inputs[p.name],groups[p.name]) for p in folders))
