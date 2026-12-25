"""Verify projected cutter stations directly from their standalone programs."""
import json
from math import cos, dist, pi, sin
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/"observed"),str(ROOT/"suite")]
from protocol import digest
from replay import lookup


def parse(s):
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?(?:e[+-]?\d+)?",s)]


def cross(a,b):
    return [a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3)]


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def check(text,folder,p):
    f=p["frame"]
    points=p["profile"][0][0]["spline"]["ctrl"]
    n=len(points)-3
    paths=re.findall(r'use side\d+ = part\("(.*?)"\)',text)
    frames=re.findall(r'cut\(import: side\d+, origin: place\((.*)\)\)',text)
    assert len(paths)==len(frames)==n
    errors=[]
    for i,(path,placement) in enumerate(zip(paths,frames)):
        tool=(folder/path).read_text()
        a,b,c,d=points[i:i+4]
        # Uniform B-spline segment, evaluated as a weighted sum of controls.
        def source(t):
            basis=[(1-t)**3,4-6*t*t+3*t**3,1+3*t+3*t*t-3*t**3,t**3]
            return [dot(basis,q)/6 for q in zip(a,b,c,d)]
        coords=parse(placement)
        o,z,x=coords[:3],coords[3:6],coords[6:]
        y=cross(z,x)
        def local(v):
            q=[dot([j-k for j,k in zip(v,o)],u) for u in (x,y,z)]
            return [dot([j-k for j,k in zip(q,f["origin"])],f[key]) for key in "xyz"]
        sections=[]
        for h,line in re.findall(r"on xy\((.*?)\) \{ .*? = path\((.*)\) \}",tool):
            stations=[local([*parse(q),float(h)]) for q in re.findall(r"\[([^\[\]]+)\]",line)]
            assert len(stations)==6
            sections.append(stations)
        base,cap=sections
        for low,high in zip(base,cap):
            errors.append(dist(low[:2],high[:2]))
            assert low[2]<0 and high[2]>p["height"]
        # Chord-length knots along the actual tilted plane.
        knots=[0]
        for j in range(3):
            knots.append(knots[-1]+dist(base[j],base[j+1]))
        knots=[v/knots[-1] for v in knots]
        def interpolated(t):
            return [sum(row[k]*weight(t,k) for k in range(4)) for row in zip(*base[:4])]
        def weight(t,k):
            w=1
            for j in range(4):
                if j!=k:
                    w*=(t-knots[j])/(knots[k]-knots[j])
            return w
        backwards=dist(base[0][:2],source(1))<dist(base[0][:2],source(0))
        scale=1
        if "clipped = cut(" in tool:
            candidates=(1.125,1.25,1.5,1.75,2,2.5,3,4,5,6,8)
            scale=min(candidates,key=lambda t:dist(source(1-t if backwards else t),base[3][:2]))
            values=parse(re.search(r"limit on place\((.*)\) \{",tool)[1])
            normal=values[3:6]
            for t in (0,1):
                q=interpolated(t/scale)
                world=[u+q[2]*v for u,v in zip(f["origin"],f["z"])]
                world=[u+q[0]*v+q[1]*w for u,v,w in zip(world,f["x"],f["y"])]
                toolpoint=[o[j]+sum(world[k]*axis[j] for k,axis in enumerate((x,y,z))) for j in range(3)]
                side=dot(normal,toolpoint)
                if t==0:
                    assert side>0
                else:
                    errors.append(abs(side))
        # Four distinct parameters identify both coordinate cubics.
        for t in (0,1/3,2/3,1):
            errors.append(dist(interpolated(t/scale)[:2],source(1-t if backwards else t)))
    assert max(errors)<1e-9, max(errors)
    return max(errors)


def demo():
    for sub,radii in [(".",[4,4.2,4.1,4.1,4,4,4,4.2]),
                      ("continued",[4,4.8,3,4,4,3.3,4.9,4.8])]:
        folder=Path(__file__).parent/sub
        pts=[[r*cos(i*pi/4),r*sin(i*pi/4)] for i,r in enumerate(radii)]
        p=dict(height=3,profile=[[dict(spline=dict(ctrl=pts+pts[:3]))]],
               frame=dict(origin=[0]*3,x=[1,0,0],y=[0,1,0],z=[0,0,1]))
        err=check((folder/"demo.part").read_text(),folder,p)
        print(sub,"max error",err)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    if len(sys.argv)==1:
        demo()
    else:
        index=int(sys.argv[1])
        assert index in (1,2)
        errors=[]
        for line in sys.stdin:
            name,raw=line.split(" ",1)
            folder=Path(sys.argv[2])/"cases"/name
            request=json.loads(raw)
            entry=lookup(folder)[digest(request)]
            assert entry["file"]==f"0{index}-extrude.part"
            errors.append(check((folder/entry["file"]).read_text(),folder,request))
        print(len(errors),"prisms, maximum discrepancy",max(errors))
