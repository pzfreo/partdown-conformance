"""Classify continuation requirements without judging any model."""
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"observed"))
from families.projected import extension


def read(path):
    result={}
    with open(path) as source:
        for line in source:
            name,raw=line.split(" ",1)
            if not name.startswith("spline-prisms-"):
                continue
            shape=json.loads(raw)
            ctrl=shape["profile"][0][0]["spline"]["ctrl"]
            n=len(ctrl)-3
            center=tuple(sum(row)/n for row in zip(*ctrl[:n]))
            spans=[extension(ctrl[i:i+4],center) for i in range(n)]
            result[name]=n,round(max(s[2][0] for s in spans),5),sum(s[4] is not None for s in spans)
    return result


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    first,second=map(read,sys.argv[1:])
    assert len(first)==60 and first.keys()==second.keys()
    writer=csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(["id","spans_a","stretch_a","trims_a","spans_b","stretch_b","trims_b","family","phase"])
    groups={}
    for i in first:
        n=first[i][2]+second[i][2]
        if n:
            group="Few continuations" if n<=2 else "Several continuations" if n<=4 else "Many continuations"
            groups.setdefault(group,[]).append((first[i][0]+second[i][0],max(first[i][1],second[i][1]),i))
    assert sorted(map(len,groups.values()))==[6,22,23]
    selections={}
    for group,items in groups.items():
        for k,(_,_,i) in enumerate(sorted(items)):
            selections[i]=group,"pilot" if k in (0,len(items)//2,len(items)-1) else "expand"
    for i in sorted(first):
        writer.writerow([i,*first[i],*second[i],*selections.get(i,("Unextended","round92"))])
