"""Exact fitting limits for curved all-edge rounds and spherical openings."""
from math import acos, dist, hypot, pi, sqrt

WORLD = dict(origin=[0,0,0], x=[1,0,0], y=[0,1,0], z=[0,0,1])


def applies(p):
    return (p.get("kind")=="extrude" and bool(p.get("profile"))
            and len(p["profile"][0])==2 and "arc" in p["profile"][0][1]
            or p.get("op")=="difference" and p["a"].get("kind")=="sphere"
            and p["b"].get("kind")=="box" or p.get("kind")=="sphere" and p["radius"]>0)


def check(condition):
    if not condition:
        raise ValueError("unverified rolling limit")


def curved(p, r, points):
    check(p["frame"]==WORLD)
    edges,=p["profile"]
    a,b=edges
    arc=b["arc"]
    big=arc["radius"]
    h=p["height"]
    check(big>0 and h>2*r and len(points)==6)
    if "line" in a:
        check(a["line"]==[[-big,0],[big,0]] and arc["center"]==[0,0])
        check(arc["start"]==0 and arc["sweep"]==pi)
        width=big/2
        posts=[[big,0],[-big,0]]
        caps=[[0,big],[0,0]]
    else:
        d=arc["center"][0]
        check(0<d<big)
        angle=acos(d/big)
        for edge,x,start in ((a,-d,-angle),(b,d,pi-angle)):
            e=edge["arc"]
            check(e["radius"]==big and e["center"]==[x,0])
            check(abs(e["sweep"]-2*angle)<1e-12 and abs(e["start"]-start)<1e-12)
        width=big-d
        y=sqrt(big*big-d*d)
        posts=[[0,y],[0,-y]]
        caps=[[width,0],[-width,0]]
    expected=[q+[h/2] for q in posts]+[q+[z] for q in caps for z in (0,h)]
    check(r>width and all(any(dist(q,pick)<1e-12 for pick in points) for q in expected))
    return "Curved prism", "kernel: invalid input: a fillet that touches neither face"


def limit(p):
    stock,f=p["a"],p["feature"]
    check(f["act"]==p["op"]=="fillet")
    r,points=f["size"],f["points"]
    check(r>0)
    if stock.get("kind")=="extrude":
        return curved(stock,r,points)
    check(stock.get("op")=="difference" and stock["a"]["frame"]==WORLD)
    big=stock["a"]["radius"]
    box=stock["b"]
    x,y,z=box["frame"]["origin"]
    check(box["frame"]==dict(WORLD,origin=[x,y,0]))
    w,d,h=box["size"]
    wall=x+w
    check(h>big>r and min(w,d,wall)>0 and y<0<y+d)
    span=sqrt(big**2-wall**2)
    reach=sqrt((big-r)**2-(wall+r)**2)
    check(span>max(-y,y+d) and len(points) in (1,2))
    check(all(q[2]>0 and abs(hypot(*q)-big)<1e-12 for q in points))
    check(dist(points[0][:2],[wall,y+d/2])<1e-12)
    if len(points)==2:
        check(dist(points[1][:2],[x+w/2,y])<1e-12 and reach < -y)
        return "Paired walls", f"kernel: invalid input: a fillet of radius {r} whose ball cannot reach the corner of the hole"
    check(reach<min(-y,y+d))
    return "Single wall", "kernel: invalid input: a blend on a circle whose section runs on round it under the face it ends on"
