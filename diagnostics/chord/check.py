"""Intersect the standalone chord polygon with the two original cubic loops."""
from math import cos, dist, sin, sqrt, tau
from pathlib import Path
import csv
import json
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"diagnostics"))
from projected.check import check,parse


def controls(side):
    angles=[tau*(k%10)/10 for k in range(13)]
    pts=[(14*cos(t),8*sin(t)+5*cos(2*t)) for t in angles]
    return [(10-x,-y) for x,y in pts] if side else pts


def point(pts,k,t):
    weights=((1-t)**3,4-6*t*t+3*t**3,1+3*t+3*t*t-3*t**3,t**3)
    return tuple(sum(x*w for x,w in zip(row,weights))/6 for row in zip(*pts[k:k+4]))


def roots(pts,origin,normal):
    def signed(p):
        return sum((x-y)*n for x,y,n in zip(p,origin,normal))
    for k in range(10):
        a,b,c,d=map(signed,pts[k:k+4])
        # Derivative of signed distance on this span.
        u,v,w=(-a+3*b-3*c+d)/2,a-2*b+c,(c-a)/2
        turns=[]
        if abs(u)<1e-12:
            if abs(v)>1e-12:
                turns.append(-w/v)
        elif v*v>=4*u*w:
            turns=[(-v+s*sqrt(v*v-4*u*w))/(2*u) for s in (-1,1)]
        bounds=[0,*sorted(t for t in turns if 0<t<1),1]
        def at(t):
            return point(pts,k,t)
        for l,h in zip(bounds,bounds[1:]):
            start=signed(at(l))
            end=signed(at(h))
            assert min(abs(start),abs(end))>1e-10
            if start*end>0:
                continue
            for _ in range(55):
                m=(l+h)/2
                if start*signed(at(m))>0:
                    l=m
                else:
                    h=m
            yield at((l+h)/2)


def verify(folder):
    if 'against-spline' not in folder.name:
        return
    entry=json.loads((folder/'index.json').read_text())['steps'][-1]
    part=(folder/entry["file"]).read_text()
    coords=parse(re.search(r'chord = polygon\((.+)\)',part)[1])
    assert len(coords)==8
    polygon=list(zip(coords[::2],coords[1::2]))
    union='setback = extrude(tip,6' in part
    assert union or 'setback = cut(tip,from:-7' in part
    loops=list(map(controls,(0,1)))
    hits={}
    for j,(a,b) in enumerate(zip(polygon,polygon[1:]+polygon[:1])):
        for side,pts in enumerate(loops):
            for q in roots(pts,a,(a[1]-b[1],b[0]-a[0])):
                if abs(dist(q,a)+dist(q,b)-dist(a,b))>1e-9:
                    continue
                inside=sum(x>q[0] for x,y in roots(loops[1-side],q,(0,1)))%2
                if bool(inside)!=union:
                    assert j==0 and side not in hits
                    hits[side]=q
    assert len(hits)==2
    for side,pts in enumerate(loops):
        path,=folder.glob(f"0{side+1}-extrude.part")
        stock=dict(height=6,frame=dict(origin=[0]*3,x=[1,0,0],y=[0,1,0],z=[0,0,1]),
                   profile=[[dict(spline=dict(ctrl=pts))]])
        assert check(path.read_text(),folder,stock)<1e-9
    with Path(__file__).with_name("witnesses.csv").open() as inp:
        row,=[r for r in csv.DictReader(inp) if r["id"]==folder.name]
    q=float(row["x"]),float(row["y"])
    assert union==(row["op"]=="union")
    for k,d in enumerate(("a","b")):
        assert abs(dist(q,hits[k])-float(row[d]))<1e-10
    return hits


if __name__=="__main__":
    for index in Path(sys.argv[1]).rglob('index.json'):
        if 'against-spline' in index.parent.name:
            print(index.parent.name,verify(index.parent))
