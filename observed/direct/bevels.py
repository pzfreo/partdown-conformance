"""Make an unequal planar bevel by clipping a symmetric one to the original stock."""
from math import asin, cos, dist, hypot, sin, sqrt

from families.contacts import append
from families.followup import EPS, require
from families.pivot import path
from rounds import sweep
from solids import local, shifted
from translate import num, place, vec


def clipped(p,region,a,b,corner,reach):
    # Place the chord endpoints on the chamfer plane. An oversized
    # right-angle wedge leaves all other stock boundaries untouched.
    x,y = [u-v for u,v in zip(b,a)]
    length = hypot(x,y)
    t = [x/length,y/length]
    n = [-t[1],t[0]]
    mid = [(u+v)/2 for u,v in zip(a,b)]
    require(sum((u-v)*c for u,v,c in zip(corner,mid,n))<0)
    def point(depth,side):
        return [m+depth*k+side*j for m,k,j in zip(mid,n,t)]
    apex = point(-reach,0)
    square = path(apex,point(reach,-2*reach),point(3*reach,0),point(reach,2*reach))
    text = sweep(p,square)
    pick = shifted(p,[*apex,p["height"]/2])["frame"]["origin"]
    text = text[:-2]+f"  bevel = chamfer(edges(near: {vec(pick)}),{num(sqrt(2)*reach)})\n}}\n"
    f = p["frame"]
    return append(text,place(f["origin"],f["z"],f["x"]),region,"cut({plan},both:true,depth:"+num(3*p["height"])+",outside:true)")


def render(req):
    p,points,ds = req["a"],req["points"],req["values"]
    if req["action"]=="chamfer_distances":
        from families.sections import unequal
        from worker import source
        unequal(p,points,ds)
        text = source(p)[:-2]
        for j,(pt,d) in enumerate(zip(points,ds,strict=True)):
            text += f"  bevel{j} = chamfer(edges(near: {vec(pt)}),{num(d)})\n"
        return text+"}\n"
    require(req["action"]=="chamfer_two" and p["kind"]=="extrude")
    e, = p["profile"]
    if len(e)==2:
        from families.chords import render as chord
        chord(req)
        r = e[1]["arc"]["radius"]
        angle = 2*asin(ds[1]/(2*r))
        return clipped(p,path([r,0],[-r,0,0,r]),[r-ds[0],0],
                       [r*cos(angle),r*sin(angle)],[r,0],6*r)
    from rounds import bevel_points
    vs,i,pair = bevel_points(p,points,ds)
    reach = 3*max(dist(v,vs[i]) for v in vs)
    return clipped(p,path(*vs),*pair,vs[i],reach)
