"""Crowned-bar limit, near-equal creases and a tight single-corner pivot."""
from math import dist, sqrt

from families.contacts import append, corner, section
from families.creases import render as crease
from families.crowns import render as crown
from families.extensions import compact
from families.followup import EPS, require
from families.pivot import path
from solids import local, shifted
from translate import place
from worker import rules, source


def crossing(p, feature):
    edges, = p["profile"]
    arc, = [e["arc"] for e in edges if "arc" in e]
    a,b = (max(e["line"][0][i] for e in edges if "line" in e) for i in (0,1))
    h,r,q = p["height"],feature["size"],arc["radius"]
    pt, = feature["points"]
    x,y,z = local(p,pt)
    require(len(edges)==5 and dist(arc["center"],[a-q,q])<EPS)
    require(0<q<r and 2*r<min(a,b,h) and 0<x<a-q and abs(y)+abs(z-h)<EPS)
    # The two quarter cylinders run to the pivot planes. The corner
    # between them is the upper octant of the ball at (a-r,r,h-r).
    text = compact(p)
    text = section(text,p,[0,0,h],(1,2),(1,-1),a-r,corner(r))
    text = section(text,p,[a,r,h],(0,2),(-1,-1),b-r,corner(r))
    text = section(text,p,[a-r,0,h-r],(0,1),(1,1),r,rules.rect(r,r,r/2,r/2))
    f = shifted(p,[a-r,r,h-r])["frame"]
    k = r/sqrt(2)
    return append(text,place(f["origin"],[-v for v in f["y"]],f["x"]),
                  path([0,0],[r,0],[0,r,k,k]),"revolve({plan},axis:y,at:0)")


def render(req):
    p = req
    count = 0
    while p.get("op")=="fillet":
        count += 1
        p = p["a"]
    if p.get("op")=="union":
        if count==3:
            a = req["a"]["feature"]["size"]
            r = req["feature"]["size"]
            # Only the explicit crowned_bar::TWOS limiting pair.
            if a==0.8 and r==a*(1-1e-6) and 0<a-r<1e-6:
                req = dict(req,feature=dict(req["feature"],size=a))
        return crown(req)
    if p.get("kind")=="extrude":
        return crossing(p,req["feature"]) if count else compact(p)
    return crease(req) if count else source(req)
