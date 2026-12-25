"""Ordered finishes on angles and bars, and perpendicular ring contacts."""
import re
from math import dist, sqrt

from families import analytic_edges, crowns, ruled_edges
from families.followup import require, EPS
from families.near_edges import NUMBER
from solids import local
from translate import num, vec
from worker import source


def near(name, point, size):
    return f"  {name} = fillet(edges(near: {vec(point)}),{num(size)})\n"


def drafted(stock, edits):
    sections, segments = ruled_edges.angle_geometry(stock)
    mids = [[(u+v)/2 for u,v in zip(a,b)] for a,b in segments]
    require(1 <= len(edits) <= 2)
    p, = edits[0]["points"]
    require(dist(p,mids[15]) < EPS)  # fourth upright, the only inside corner
    text = ruled_edges.loft("xy", sections)+near("inside",p,edits[0]["size"])
    if len(edits) == 2:
        # The two cap edges at the rounded corner become one tangent
        # chain per cap. Each chain retains its incoming witness.
        points = edits[1]["points"]
        expected = [q for i,q in enumerate(mids) if i not in (3,9,15)]
        require(len(points)==len(expected) and
                all(sum(dist(q,p)<EPS for p in points)==1 for q in expected))
        text += f"  finish = fillet(edges(wedge),{num(edits[1]['size'])})\n"
    return text+"}\n"


def bar(req, stock, edits):
    if len(edits) < 3:
        return crowns.render(req)
    require(len(edits)==3)
    text = crowns.render(req["a"])
    f = edits[2]
    r = f["size"]
    require(r <= 0.6 and edits[1]["size"] == 0.8)
    coords = [local(stock["b"],p) for p in f["points"]]
    require(len(coords)==2 and all(any(
        5<x<12 and abs(y-sign*1.5)+abs(z-2.5-sqrt(6.75)) < EPS
        for x,y,z in coords) for sign in (-1,1)))
    a,b = f["points"]
    return text[:-2]+near("sideA",a,r)+near("sideB",b,r)+"}\n"


def rings(req):
    # Rotation through pi about local Y reverses both the axis and the
    # radial zero direction of a complete torus without changing its set.
    def reverse(p):
        f = p["frame"]
        return dict(p, frame=dict(f,x=[-v for v in f["x"]],z=[-v for v in f["z"]]))
    def change(p):
        if p.get("kind") == "torus" and p["frame"]["origin"] == [0,0,0]:
            return reverse(p)
        if "a" in p:
            return dict(p,a=change(p["a"]))
        return p
    return analytic_edges.render(change(req))


def check(text):
    n = NUMBER
    if "  inside = " in text or "  sideA = " in text:
        names = ["inside"] if "  inside = " in text else ["sideA","sideB"]
        for name in names:
            pattern = rf"  {name} = fillet\(edges\(near: \[{n},{n},{n}\]\),({n})\)\n"
            match, = re.finditer(pattern,text)
            assert float(match[1])>0
            text = text[:match.start()]+text[match.end():]
    if "  wedge = " in text:
        ruled_edges.check(text)
    else:
        analytic_edges.check(text)


def render(req):
    stock, edits = req, []
    while stock.get("op") == "fillet":
        f = stock["feature"]
        require(f["act"]=="fillet" and f["size"]>0)
        edits.insert(0,f)
        stock = stock["a"]
    if stock.get("op")=="union" and stock["a"].get("kind")=="extrude":
        text = bar(req,stock,edits)
    elif stock.get("op")=="union" and stock["a"].get("op")=="intersection":
        text = drafted(stock,edits) if edits else ruled_edges.render(stock)
    elif stock.get("kind")=="torus" or stock.get("op") in ("union","difference","chamfer"):
        text = rings(req)
    else:
        text = source(req)
    check(text)
    return text
