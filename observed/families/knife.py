"""Grooved knife edges, tight pivots and half-thickness limits."""
from math import asin, atan2, dist, pi, sqrt

from edges import roll
from families.extensions import compact
from families.followup import EPS, at, require, tangent
from families.limits import plate
from families.linear import box
from families.models import arc, line
from solids import local
from worker import source


def groove(p, edges, f):
    a,b,c,d = edges
    R,h = c["arc"]["center"]
    require(c["arc"]["radius"]==R and c["arc"]["start"]==0 and c["arc"]["sweep"]==-pi)
    require([a,b,d] == [line([0,0],[2*R,0]),line([2*R,0],[2*R,h]),line([0,h],[0,0])])
    q, = f["points"]
    x,y,z = local(p,q)
    r = f["size"]
    require(0<z<p["height"] and dist([x,y],[0,h])<EPS and 0<r<R<h)
    if f["act"]=="fillet":
        # The new centre is r from the wall and R+r from the groove axis.
        drop = 2*sqrt(R*r)
        angle = atan2(drop,R-r)
        join = arc([r,h-drop],r,angle,pi)
    else:
        require(f["act"]=="chamfer")
        drop = r
        angle = 2*asin(r/(2*R))
        join = line(at([R,h],R,angle-pi),[0,h-r])
    require(drop<h)
    return compact(dict(p,profile=[[a,b,arc([R,h],R,0,angle-pi),join,line([0,h-drop],[0,0])]]))


def upright(p,edges,first,second):
    vs = [e["line"][0] for e in edges]
    h,rho = p["height"],first["size"]
    require(len(first["points"])==len(vs))
    pts = [local(p,q) for q in first["points"]]
    require(all(0<q[2]<h for q in pts) and
            all(sum(dist(q[:2],v)<EPS for q in pts)==1 for v in vs))
    corners = [tangent(vs[i-1],v,v,vs[(i+1)%len(vs)],rho) for i,v in enumerate(vs)]
    outer = []
    for i,(a,curve,b) in enumerate(corners):
        outer.extend([line(corners[i-1][2],a),curve])
    if not second:
        return compact(dict(p,profile=[outer]))
    q, = second["points"]
    x,y,z = local(p,q)
    require(abs(z-h)<EPS and any(dist([x,y],a)+dist([x,y],b)-dist(a,b)<EPS
            for a,b in [e["line"] for e in outer[::2]]))
    r = min(second["size"],rho)
    require(0<r<=rho<h and abs(second["size"]-rho)<=1e-6)
    core = [curve["arc"]["center"] for _,curve,_ in corners]
    section = [line([0,0],[rho,0]),line([rho,0],[rho,h-r]),arc([rho-r,h-r],r,0,pi/2)]
    if rho>r:
        section.append(line([rho-r,h],[0,h]))
    section.append(line([0,h],[0,0]))
    return source(roll(p,core,section))


def render(req):
    if req.get("op") not in ("fillet","chamfer"):
        return source(req)
    p,first,second = req["a"],req["feature"],None
    if p.get("op")=="fillet":
        p,first,second = p["a"],p["feature"],first
    if p.get("kind")=="box":
        return box(p,first,second)
    edges, = p["profile"]
    if any("arc" in e for e in edges):
        return groove(p,edges,first)
    if len(first["points"])==3*len(edges):
        return plate(p,first)
    return upright(p,edges,first,second)
