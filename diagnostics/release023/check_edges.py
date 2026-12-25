"""Check the full set of edited outlines and clipped corners from constructor JSONL."""
import json
from math import dist, sqrt
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"observed"/"direct"))
from exercise import audit, read


def corner(text, p):
    w = p["stock"]["size"]
    assert p["stock"]["frame"] == dict(origin=[0]*3,x=[1,0,0],y=[0,1,0],z=[0,0,1])
    r = p["size"]
    s, = p["radii"]
    origin, normal = re.search(r"plan1 on place\(origin:(\[.*?\]),z:(\[.*?\])",text).groups()
    assert dist(json.loads(normal),[-1/sqrt(3)]*3)<1e-12
    leg = sum(w)-sum(json.loads(origin))
    assert abs(leg+sqrt(3)*r-3*r-(s-r))<1e-12
    assert text.count(" = fillet(")==1
    line, = [line for line in text.splitlines() if " = fillet(" in line]
    assert float(line.rsplit(",",1)[1][:-1])==r
    witnesses = [json.loads(t) for t in re.findall(r"edges\(near: (\[.*?\])\)",line)]
    assert len(witnesses)==6
    edges = set()
    for q in witnesses:
        deficits = [x-y for x,y in zip(w,q,strict=True)]
        active = tuple(j for j,t in enumerate(deficits) if t>1e-12)
        assert min(deficits)>=0
        if len(active)==1:
            j, = active
            assert 0<q[j]<w[j]-leg
        else:
            assert len(active)==2 and abs(sum(deficits)-leg)<1e-12
        edges.add(active)
    assert len(edges)==6


def main():
    inputs = {p["id"]:p for p in map(json.loads,sys.stdin)
              if p["family"] in ("shrink-chamfered-boxes","fillet-setbacks")}
    rows = read(HERE/"edges023.csv")
    assert len(rows)==len(inputs)==26 and set(inputs)=={r["id"] for r in rows}
    for phase in ("pilot","expand"):
        folder = HERE/"edges023"/phase
        selected = [r for r in rows if r["phase"]==phase]
        verdicts = {r["id"]:(r["outcome"],r["result"]) for r in read(folder/"outcomes.csv")}
        assert set(verdicts.values())=={("pass","1e-7")}
        audit(folder,selected,verdicts)
        for row in selected:
            p = inputs[row["id"]]
            path = folder/"cases"/row["id"]
            edits = list(path.glob("*-"+row["request"]+".part"))
            if p["family"]=="fillet-setbacks":
                step, = edits
                corner(step.read_text(),p)
                witness, = path.glob("*-difference.part")
                corner(witness.read_text(),p)
            else:
                assert len(edits)==2
                for edit in edits:
                    text = edit.read_text()
                    assert "path([0.0,0.0],line([4.0,0.0]),line([4.0,2.4]),line([3.4,3.0]),line([0.0,3.0]))" in text
                    assert f'offset(outline,{p["size"]})' in text
        print(phase,len(selected),"verified")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
