"""Finish two tangent runs on longer stock, then restore the original ends."""
from math import dist, pi

from families.extensions import compact, contains
from families.followup import EPS, require
from families.linear import box
from families.placed_rims import render as rim, validate_finish
from profiles import rounded
from solids import local, shifted
from worker import append_cut, place, rules


def contour(a,b,h,rho,r,frame):
    require(0 < rho < r and r*(2+2**0.5) < min(a,b,h))
    # An auxiliary corner's free zone reaches (1+sqrt(2))*r from its
    # pivot, itself r in from the end. Four radii keeps it outside.
    e = 4*r
    vertices = [[-e,0],[a,0],[a,b+e],[-e,b+e]]
    loop = rounded(vertices,{k:("fillet",rho) for k in range(4)})
    stock = dict(kind="extrude",frame=frame,height=h,profile=[loop])
    point = shifted(stock,[a/2,0,h])["frame"]["origin"]
    text = rim(dict(op="fillet",a=stock,feature=dict(size=r,act="fillet",points=[point])))
    plane = place(frame["origin"],frame["z"],frame["x"])
    limit = 2*(a+b+h+e)
    for x,y in ((-limit/2,0),(0,b+limit/2)):
        text = append_cut(text,plane,rules.rect(limit,limit,x,y),2*limit,-limit)
    return text


def finish(req):
    if req.get("op")=="difference":
        from families.contacts import append
        ball = req["b"]
        require(ball["kind"]=="sphere")
        r = ball["radius"]
        plane = place(ball["frame"]["origin"],[0,-1,0],[1,0,0])
        return append(finish(req["a"]),plane,rules.arc([0,-r],[0,r],[r,0]),
                      "cut({plan},axis:y,at:0)")
    if req.get("op")!="fillet":
        return compact(req)
    p,feature = req["a"],req["feature"]
    point, = feature["points"]
    r = feature["size"]
    if p.get("kind")=="box":
        return box(p,feature,None)
    if p.get("op")=="fillet":
        first,p = p["feature"],p["a"]
        require(p["kind"]=="box" and first["act"]=="fillet")
        h,a,b = p["size"]
        rho = first["size"]
        seed, = first["points"]
        x,y,z = local(p,seed)
        require(0<x<h and abs(y)+abs(z-b)<EPS)
        X,Y,Z = local(p,point)
        require(abs(X-h)+abs(Z-b)<EPS and rho<Y<a)
        # (u,v,w) maps to (w, a-u, b-v) in the box frame.
        f = shifted(p,[0,a,b])["frame"]
        frame = dict(origin=f["origin"],x=[-x for x in f["y"]],
                     y=[-x for x in f["z"]],z=f["x"])
        return contour(a,b,h,rho,r,frame)
    require(p.get("kind")=="extrude")
    edges, = p["profile"]
    e0,curve,e1,e2,e3 = edges
    a,b = e1["line"][1]
    arc = curve["arc"]
    rho = arc["radius"]
    require(dist(arc["center"],[a-rho,rho])<EPS and
            abs(arc["start"]+pi/2)+abs(arc["sweep"]-pi/2)<EPS)
    for line,u,v in [(e0,[0,0],[a-rho,0]),(e1,[a,rho],[a,b]),
                     (e2,[a,b],[0,b]),(e3,[0,b],[0,0])]:
        require(dist(line["line"][0],u)+dist(line["line"][1],v)<EPS)
    x,y,z = local(p,point)
    require(abs(z-p["height"])<EPS and contains(e0,[x,y]))
    return contour(a,b,p["height"],rho,r,p["frame"])


def render(req):
    text = finish(req)
    validate_finish(text)
    return text
