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


def rotary(req):
    from math import pi
    from families import meridian_cuts, oval_edges
    from families.followup import third, turned
    from translate import loop
    p,points,ds = req["a"],req["points"],req["values"]
    require(req["action"]=="chamfer_two" and p["kind"]=="revolve")
    edges, = p["profile"]
    inside = len(edges)==2
    if inside:
        third(req)
        arc = edges[0]["arc"]
        radius = arc["radius"]
        start = edges[1]["line"][0]
        theta = arc["start"]+arc["sweep"]-2*asin(ds[1]/(2*radius))
        u = [start[0],start[1]-ds[0]]
        v = [radius*cos(theta),radius*sin(theta)]
        region = loop(edges[:1],0,0)
        bound = 2*radius
    elif "conic" in edges[1]:
        meridian_cuts.bevel(req)
        region,rims = oval_edges.geometry(p)
        (a,c), = [(a,c) for a,c in oval_edges.AXES if region==oval_edges.cap(a,c)]
        (r,h), = rims
        theta = meridian_cuts.root(lambda t: dist((a*cos(t),c*sin(t)),(r,h))-ds[1],pi/6,pi/2)
        u,v = [r-ds[0],h],[a*cos(theta),c*sin(theta)]
        bound = 2*max(a,c)
    else:
        shape = turned(p,dict(act="chamfer_two",points=points,size=ds[0],radii=ds[1:]))
        u,v = shape["profile"][0][1]["line"]
        region = loop(edges[1:],0,0)
        bound = 2*(abs(v[1])+edges[1]["arc"]["radius"])
    dx,dz = [y-x for x,y in zip(u,v)]
    require(dx>0 and (inside or dz>0))
    if inside:
        k = min(.25,dx/(4*abs(dz))) if dz else .25
    else:
        k = -min(.25,dx/(4*dz),dz/(4*dx))
    # Both generating rays are extended into the material removed by
    # the final intersection. Their common apex bisects the chord.
    apex = [(u[0]+v[0])/2-k*dz,(u[1]+v[1])/2+k*dx]
    left,right = [[t+(t-a)/8 for t,a in zip(q,apex)] for q in (u,v)]
    require(0<left[0]<u[0]<apex[0]<v[0]<right[0])
    if inside:
        require(left[1]<u[1] and right[1]>0)
        require(sum(x*(y-x) for x,y in zip(v,right))>0)
        vertices = [[left[0],-bound],left,apex,right,[right[0],bound],
                    [bound,bound],[bound,-bound]]
    else:
        require(left[1]<u[1]<apex[1]<v[1]<right[1]<bound)
        vertices = [[0,left[1]],left,apex,right,[right[0],bound],[0,bound]]
    text = sweep(p,path(*vertices),True)
    pt = shifted(p,[apex[0],0,apex[1]])["frame"]["origin"]
    text = text[:-2]+f"  bevel = chamfer(edges(near: {vec(pt)}),{num(dist(apex,u))})\n}}\n"
    f = p["frame"]
    plane = place(f["origin"],[-x for x in f["y"]],f["x"])
    return append(text,plane,region,"cut({plan},axis:y,at:0,outside:true)")
