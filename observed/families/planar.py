"""Exact plane reductions for clamped bicubic slabs and incident edges."""
from math import hypot, sqrt

from families.bends import render as bends
from families.contacts import append
from families.followup import EPS, require
from families.pivot import path
from families.polyhedron import unit
from solids import dot, local, shifted
from translate import num, place
from worker import append_cut, half, rules, source


def world(p, v):
    return [sum(c*a for c,a in zip(v,row)) for row in zip(*(p["frame"][k] for k in "xyz"))]


def base(p):
    # A clamped cubic reproduces linear data at i/3.
    require(p["knots_u"] == p["knots_v"] == [0]*4+[1]*4)
    z = p["heights"]
    a = z[0][0]
    b,c = z[-1][0]-a, z[0][-1]-a
    require(z == [[a+(b*i+c*j)/3 for j in range(4)] for i in range(4)],
            "non-planar height grid")
    w,d = p["size"]
    require(min(map(min,z)) > 0 and min(w,d)>0)
    stock = dict(kind="box", frame=p["frame"], size=[w,d,max(map(max,z))+1])
    n = unit([-b/w,-c/d,1])
    top = shifted(p,[0,0,a])["frame"]["origin"]
    return half(source(stock),stock,top,world(p,[-v for v in n])), n


def wedge(a,b,c):
    if len(c)==4:
        return path(a,b,c)
    return rules.outline([tuple(rules.D(str(x)) for x in q) for q in (a,b,c)])


def rim(text,p,n,f):
    q, = f["points"]
    pt = local(p,q)
    require(abs(dot(n,pt)-p["heights"][0][0]*n[2]) < EPS)
    sides = [(i,t) for i,w in enumerate(p["size"]) for t in (0,w) if abs(pt[i]-t)<EPS]
    require(len(sides)==1)
    i,t = sides[0]
    m = [0,0,0]
    m[i] = 1 if t else -1
    # In a normal section u and v point down the side and across the top.
    k = dot(m,n)
    u = unit([k*x-y for x,y in zip(m,n)])
    v = unit([k*y-x for x,y in zip(m,n)])
    co = dot(u,v)
    si = sqrt(1-co*co)
    r = f["size"]
    run = r*si/(1-co) if f["act"]=="fillet" else r
    require(0 < run < min(*p["size"],min(map(min,p["heights"]))))
    end = [run*co,run*si]
    if f["act"]=="fillet":
        scale = 1-r/hypot(run,r)
        end += [scale*run,scale*r]
    shape = wedge([0,0],[run,0],end)
    plane = place(q,world(p,unit(rules.cross(u,v))),world(p,u))
    span = sum(p["size"])+max(map(max,p["heights"]))
    return append_cut(text,plane,shape,2*span,-span)


def post(text,p,f):
    tool = p["b"]
    require(p["op"] in ("union","difference") and tool["kind"]=="box")
    w,d,h = tool["size"]
    frame = tool["frame"]
    plane = place(frame["origin"],frame["z"],frame["x"])
    shape = rules.rect(w,d,w/2,d/2)
    if f:
        q, = f["points"]
        x,y,z = local(tool,q)
        a,b = (w if x>w/2 else 0),(d if y>d/2 else 0)
        r = f["size"]
        require(hypot(x-a,y-b)<EPS and 0<z<h and 0<r<min(w,d))
        dx,dy = (-r if a else r),(-r if b else r)
        end = [a,b+dy]
        if f["act"]=="fillet":
            t = 1-sqrt(0.5)
            end += [a+t*dx,b+t*dy]
        shape = (shape,"-",wedge([a,b],[a+dx,b],end))
    if p["op"]=="difference":
        return append_cut(text,plane,shape,h,-h)
    return append(text,plane,shape,"extrude({plan},"+num(h)+")")


def render(req):
    f = req.get("feature") if req.get("op") in ("fillet","chamfer") else None
    p = req["a"] if f else req
    if p.get("kind")=="slab":
        text,n = base(p)
        return rim(text,p,n,f) if f else text
    if p.get("a",{}).get("kind")=="slab":
        return post(base(p["a"])[0],p,f)
    return bends(req)
