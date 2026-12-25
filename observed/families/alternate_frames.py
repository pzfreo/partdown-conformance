"""Change parameterisation while preserving the original solids and witnesses."""
from math import tau

from families import analytic_edges, axial, creases, separated, touching
from families.followup import require
from families.pivot import path
from rounds import sweep
from translate import place
from worker import source
from families.contacts import append


def ring_frame(p):
    if p.get("kind")=="torus" and p["frame"]["origin"]==[0,0,0]:
        f = p["frame"]
        # A right-handed basis (-Y,-X,-Z) puts the initial meridian at -Y.
        return dict(p,frame=dict(f,**{i:[-v for v in f[j]] for i,j in zip("xyz","yxz")}))
    if "a" in p:
        return dict(p,a=ring_frame(p["a"]))
    return p


def lateral(req):
    if req.get("op")!="difference":
        return source(req)
    a,b = req["a"],req["b"]
    require(a["kind"]==b["kind"]=="box")
    def side(box):
        f = box["frame"]
        x,y,z = box["size"]
        return dict(box,size=[y,z,x],frame=dict(f,x=f["y"],y=f["z"],z=f["x"]))
    return touching.top_cut(dict(req,a=side(a),b=side(b)))


def split_disk(r):
    return path([0,-r],[0,r,r,0],[0,-r,-r,0])


def render(req):
    op = req.get("op")
    base = req
    while "a" in base:
        base = base["a"]
    if base.get("kind")=="torus":
        return analytic_edges.render(ring_frame(req))
    if op=="difference" and req["a"].get("op")=="fillet":
        ball = req["b"]
        require(ball["kind"]=="sphere")
        r = ball["radius"]
        plane = place(ball["frame"]["origin"],[0,-1,0],[1,0,0])
        return append(render(req["a"]),plane,path([0,-r],[0,r,r,0]),
                          "cut({plan},axis:y,at:0)")
    if op=="fillet":
        return creases.render(req,base=lateral)
    if req.get("kind")=="revolve":
        require(req["angle"]==tau)
        return separated.horn(req,rotate=True)
    if op in ("union","intersection","difference"):
        for i,j in (("a","b"),("b","a")):
            p,q = req[i],req[j]
            if p.get("kind")=="revolve":
                require(p["angle"]==tau)
                return separated.horn(p,q,op,i=="b",rotate=True)
            if op=="intersection" and p.get("kind")=="extrude" and q.get("kind")=="cylinder":
                axial.intersection(p,q)
                inner = p["profile"][1][0]["arc"]["radius"]
                return sweep(p,(split_disk(q["radius"]),"-",split_disk(inner)))
        if op=="difference" and base.get("kind")=="box":
            return lateral(req)
    return source(req)
