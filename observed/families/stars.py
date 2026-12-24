"""Homothetic star lofts, equal-axis conic closure and zero-size blends."""
from math import cos, dist, hypot, sin, sqrt, tau

from families.contacts import append
from families.followup import add_tool, EPS, require
from families.pivot import path
from families.separated import clip
from rounds import sweep
from solids import local, shifted
from translate import num, place
from worker import append_cut, rules, source


def star(p, other=None, op=None, reverse=False):
    edges, = p["profile"]
    top, = p["top"]
    h,s = p["height"],p["scale"]
    n = len(edges)
    require(h>0 and s>0 and n>=6 and n%2==0 and len(top)==n)
    require(all("line" in e for e in edges+top))
    vertices = [e["line"][0] for e in edges]
    radii = [hypot(*q) for q in vertices[:2]]
    a,b = radii
    angle = tau/n
    require(a*cos(angle)>b>0)
    for i,(v,w) in enumerate(zip(vertices,vertices[1:]+vertices[:1])):
        x,y = v
        expected = [z*radii[1-i%2]/radii[i%2] for z in
                    (x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle))]
        require(dist(w,expected)<EPS and edges[i]["line"][1]==w)
        require(all(dist([s*x,s*y],q)<EPS for (x,y),q in zip([v,w],top[i]["line"])))
    R = 1+h+a*max(1,s)
    if other:
        require(other["kind"] in ("box","cylinder"))
        R += dist(other["frame"]["origin"],p["frame"]["origin"])
        R += sum(other.get("size",[]))+other.get("height",0)+other.get("radius",0)
    subtract = reverse and op=="difference"

    def slab(z,depth):
        return dict(kind="box",size=[2*R,2*R,depth],frame=shifted(p,[-R,-R,z])["frame"])

    text = source(slab(-R,R) if subtract else slab(0,h))
    # Each re-entrant wedge runs parallel to its valley's sloping edge.
    # In its normal plane the projected radial direction is shortened
    # by cos(tilt), while the transverse direction is unchanged.
    slope = b*(s-1)/h
    norm = hypot(1,slope)
    L = 4*R
    width = L*norm*a*sin(angle)/(a*cos(angle)-b)
    wedge = rules.outline([tuple(rules.D(str(x)) for x in pt)
                           for pt in ((0,0),(L,-width),(L,width))])
    for x,y in vertices[1::2]:
        u,v = x/b,y/b
        def world(radial,vertical):
            return [(radial*(u*i+v*j)+vertical*k)/norm
                    for i,j,k in zip(*(p["frame"][axis] for axis in "xyz"))]
        origin = shifted(p,[x,y,0])["frame"]["origin"]
        z = world(slope,1)
        base = [q-L*t for q,t in zip(origin,z)] if subtract else origin
        plane = place(base,z,world(1,-slope))
        if subtract:
            text = append(text,plane,wedge,"extrude({plan},"+num(2*L)+")")
        else:
            text = append_cut(text,plane,wedge,2*L,-L)
    if subtract:
        text = add_tool(text,slab(h,R),False)
    if other is None:
        return text
    if subtract or op=="intersection":
        return clip(text,other,4*L+width)
    return add_tool(text,other,op=="difference")


def hemisphere(p, points=None):
    (edge,side,axis), = p["profile"]
    q = edge["conic"]
    r = q["b"][0]
    require(p["angle"]==tau and r>0 and q["w"]==sqrt(0.5) and q["a"]==[0,-r]
            and q["apex"]==[r,-r] and q["b"]==[r,0])
    require(side["line"]==[[r,0],[0,0]] and axis["line"]==[[0,0],[0,-r]])
    if points is not None:
        pt, = points
        x,y,z = local(p,pt)
        require(abs(z)<EPS and hypot(x,y)<r-EPS)
        return source(dict(kind="sphere",frame=p["frame"],radius=r))
    k = r/sqrt(2)
    return sweep(p,path([0,-r],[r,0,k,-k],[0,0]),True)


def render(req):
    op = req.get("op")
    if op in ("fillet","chamfer"):
        p,f = req["a"],req["feature"]
        require(p["kind"]=="box" and f["size"]==0 and not f.get("radii"))
        pt, = f["points"]
        x,y,z = local(p,pt)
        w,d,h = p["size"]
        require(abs(x-w)+abs(y-d)<EPS and 0<z<h)
        return source(p)
    if op=="direct" and req["action"]=="delete_faces":
        return hemisphere(req["a"],req["points"])
    if req.get("kind")=="revolve":
        return hemisphere(req)
    if req.get("kind")=="loft":
        return star(req)
    if op in ("union","difference","intersection"):
        for a,b in (("a","b"),("b","a")):
            if req[a].get("kind")=="loft":
                return star(req[a],req[b],op,a=="b")
    return source(req)
