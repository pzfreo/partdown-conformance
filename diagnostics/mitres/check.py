"""Verify disk clearance on each complete uniform cubic loop."""
from math import dist
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"diagnostics"))
from chord.check import controls,point,parse


def value(coefficients,t):
    x=0
    for a in reversed(coefficients):
        x=x*t+a
    return x


def derivative(poly):
    return [k*a for k,a in enumerate(poly) if k]


def roots(poly):
    while len(poly)>1 and abs(poly[-1])<1e-14:
        poly=poly[:-1]
    if len(poly)==1:
        return []
    cuts=[0,*roots(derivative(poly)),1]
    result=[]
    for lo,hi in zip(cuts,cuts[1:]):
        a,b=value(poly,lo),value(poly,hi)
        if lo and abs(a)<1e-10:
            result.append(lo)
        if a*b>=0:
            continue
        for _ in range(55):
            mid=(lo+hi)/2
            if a*value(poly,mid)>0:
                lo=mid
            else:
                hi=mid
        result.append((lo+hi)/2)
    return result


def nearest(pts,center):
    candidates=[]
    for k in range(10):
        # Squared distance to the disk centre has degree six.
        sq=[0.0]*7
        for (a,b,c,d),z in zip(zip(*pts[k:k+4]),center):
            poly=[(a+4*b+c)/6-z,(c-a)/2,(a-2*b+c)/2,(-a+3*b-3*c+d)/6]
            for i,x in enumerate(poly):
                for j,y in enumerate(poly):
                    sq[i+j]+=x*y
        for t in [0,1,*roots(derivative(sq))]:
            q=point(pts,k,t)
            candidates.append((dist(q,center),q))
    return min(candidates)


def verify(file):
    text=file.read_text()
    radius,x,y=parse(re.search(r'disk = circle\((.*)\)',text)[1])
    assert radius==1 and "roundTip = extrude(contact,6.0)" in text
    coords=parse(re.search(r'chord = polygon\((.*)\)',text)[1])
    a,b=coords[:2],coords[2:4]
    contacts=[]
    for side in (0,1):
        d,q=nearest(controls(side),(x,y))
        assert abs(d-radius)<1e-9
        assert abs(dist(a,q)+dist(q,b)-dist(a,b))<1e-10
        contacts.append(q)
    assert dist(*contacts)>.5
    return contacts


if __name__=="__main__":
    for p in Path(sys.argv[1]).rglob("04-fillet.part"):
        if p.parent.name.startswith("fillet-spline-against-spline-"):
            print(p.parent.name,verify(p))
