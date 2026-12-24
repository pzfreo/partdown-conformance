"""Equivalent meridians expressed as pairs of eighth turns."""
from math import sqrt

from edges import tangent_rim
from families.followup import EPS, require
from rounds import sweep
from worker import source


def render(req):
    from families.caps import radial_parts
    from families.extensions import compact
    from families.pivot import bisect, path, render as pivot
    if req.get("op")=="shell":
        return pivot(req,split=True)
    if req.get("op")!="fillet":
        return compact(req) if req.get("kind")=="extrude" else source(req)
    p,f = req["a"],req["feature"]
    if p["kind"]=="extrude":
        if any(e.get("arc",{}).get("sweep",0)<0 for e in p["profile"][0]):
            return pivot(req,split=True)
        tree = tangent_rim(p,f)
        a, = [e["arc"] for e in tree["b"]["profile"][0] if "arc" in e]
        x,z = a["center"]
        r = f["size"]
        h = p["height"]
        require(x>0 and abs(z+r-h)<EPS)
    else:
        from families.separated import render as cylinder
        cylinder(req)  # validate the selected edge and finite flat
        h,r = p["height"],f["size"]
        x,z = p["radius"]-r,h-r
    k = r/sqrt(2)
    steps = [[x+r,0],[x+r,z],[x,h,x+k,z+k],[0,h]]
    section = path([0,0],*bisect([0,0],steps))
    return sweep(p,section,True) if p["kind"]=="cylinder" else radial_parts(tree,section)
