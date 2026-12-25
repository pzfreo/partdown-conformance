"""Preserve an edge-only contact by sketching each square separately."""
from math import sqrt

from families.contacts import append
from families.creases import render as crease
from families.followup import EPS, require
from families.pivot import path
from rounds import sweep
from solids import local, shifted
from translate import num, place
from worker import append_cut, rules, source


def top_cut(req):
    if req.get("op")!="difference":
        return source(req)
    p,q = req["a"],req["b"]
    require(p["kind"]==q["kind"]=="box")
    w,d,h = q["size"]
    f = shifted(q,[w/2,d/2,h])["frame"]
    plane = place(f["origin"],f["z"],f["x"])
    return append_cut(source(p),plane,rules.rect(w,d,0,0),h)


def render(req):
    op = req.get("op")
    if op=="difference" and req["a"].get("op")=="fillet":
        ball = req["b"]
        require(ball["kind"]=="sphere")
        plane = place(ball["frame"]["origin"],[0,-1,0],[1,0,0])
        r = ball["radius"]
        return append(render(req["a"]),plane,path([0,-r],[0,r,r,0]),
                      "cut({plan},axis:y,at:0)")
    p = req["a"] if op in ("fillet","chamfer") else req
    if p.get("op") in ("fillet","difference"):
        return crease(req,base=top_cut)
    if p.get("kind")!="extrude":
        return top_cut(req)
    s = p["height"]
    vertices = [(0,0),(s,0),(s,s),(2*s,s),(2*s,2*s),(s,2*s),(s,s),(0,s)]
    edges, = p["profile"]
    require(s>0 and len(edges)==8)
    for e,u,v in zip(edges,vertices,vertices[1:]+vertices[:1]):
        require(e["line"]==[list(u),list(v)])
    section = rules.rect(s,s,s/2,s/2)
    if op:
        feature = req["feature"]
        point, = feature["points"]
        x,y,z = local(p,point)
        r = feature["size"]
        require(0<r<s and abs(x)+abs(y)<EPS and 0<z<s)
        if op=="fillet":
            k = r-r/sqrt(2)
            section = path([0,r],[r,0,k,k],[s,0],[s,s],[0,s])
        else:
            require(op=="chamfer")
            section = rules.outline([(rules.D(str(a)),rules.D(str(b)))
                                     for a,b in [(0,r),(r,0),(s,0),(s,s),(0,s)]])
    f = p["frame"]
    plane = place(f["origin"],f["z"],f["x"])
    return append(sweep(p,section),plane,rules.rect(s,s,1.5*s,1.5*s),
                  "extrude({plan},"+num(s)+")")
