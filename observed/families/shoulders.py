"""A convex prism cut at the chords and restored with elliptic segments."""
from math import dist, hypot, sqrt
import re

from families.contacts import append
from families.envelopes import polygon
from families.followup import require
from families.near_edges import NUMBER
from rounds import sweep
from solids import local, shifted
from translate import num, place
from worker import rules, validate


def check(text):
    pattern = rf"ellipse\(({NUMBER}),({NUMBER}),center:\[({NUMBER}),0\]\)"
    for a,b,c in re.findall(pattern,text):
        assert 0 < float(a) < 2*float(c) and float(b)>0
    validate(re.sub(pattern,"circle(r:1,center:[0,0])",text))


def corner(a,b,c,d,w):
    # Local X is the inward bisector. The contacts are (h,±k).
    def contact(p):
        t = d/dist(b,p)
        require(0<t<0.5)
        return [x+t*(y-x) for x,y in zip(b,p)]
    u,v = contact(a),contact(c)
    direction = [(i+j)/2-l for i,j,l in zip(u,v,b)]
    h,k = hypot(*direction),dist(u,v)/2
    require(min(h,k)>0)
    center = h/(1-w*w)
    rx,ry = w*center,k/sqrt(1-w*w)
    oval = f"ellipse({num(2*rx)},{num(2*ry)},center:[{num(center)},0])"
    window = rules.rect(2*h,4*ry,0,0)
    return [u,v], [x/h for x in direction], (oval,"&",window)


def render(req):
    direct = req.get("op")=="direct"
    p = req["a"] if direct else req
    require(p["kind"]=="extrude")
    edges, = p["profile"]
    points = [e["line"][0] for e in edges]
    require([e["line"][1] for e in edges]==points[1:]+points[:1])
    if not direct:
        return sweep(p,polygon(*points))
    require(req["action"]=="fillet_conic")
    d,rho = req["values"]
    require(d>0 and 0<rho<1)
    w = rho/(1-rho)
    require(w<1,"non-elliptic shoulder needs a different section")
    selected = set()
    for edge in req["points"]:
        x,y,z = local(p,edge)
        i, = [i for i,b in enumerate(points) if dist((x,y),b)<1e-8]
        require(0<z<p["height"])
        selected.add(i)
    require(selected and len(selected)==len(req["points"]))
    f = p["frame"]
    chords,segments = [],[]
    for i,b in enumerate(points):
        if i not in selected:
            chords.append(b)
            continue
        pair,axis,region = corner(points[i-1],b,points[(i+1)%len(points)],d,w)
        chords.extend(pair)
        origin = shifted(p,[*b,0])["frame"]["origin"]
        x = [axis[0]*a+axis[1]*b for a,b in zip(f["x"],f["y"])]
        segments.append((place(origin,f["z"],x),region))
    text = sweep(p,polygon(*chords))
    for plane,region in segments:
        text = append(text,plane,region,"extrude({plan},"+num(p["height"])+")")
    check(text)
    return text
