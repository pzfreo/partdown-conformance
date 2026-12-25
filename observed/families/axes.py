"""Intersect coaxial spline prisms by clipping a common slab twice."""
from math import dist

from families import projected
from families.followup import require
from solids import local, shifted
from worker import Program


def render(req):
    if req.get("op")!="intersection":
        return projected.render(req,True)
    a,b=req["a"],req["b"]
    if a["frame"]["z"]!=b["frame"]["z"]:
        # A tilted pair has no common axial interval. Use the other
        # operand as the stock for the relative complement.
        return projected.render(dict(req,a=b,b=a),True)
    z=local(a,b["frame"]["origin"])[2]
    lo=max(0,z)
    hi=min(a["height"],z+b["height"])
    require(hi>lo)
    def slab(p,offset):
        return dict(shifted(p,[0,0,offset]),height=hi-lo)

    # Each exterior strip reaches at least four control radii from its
    # own centre. The first profile must fit inside that disk for B.
    def hull(p):
        pts=p["profile"][0][0]["spline"]["ctrl"][:-3]
        c=[sum(q)/len(pts) for q in zip(*pts)]
        return c,max(dist(c,q) for q in pts)
    ca,ra=hull(a)
    cb,rb=hull(b)
    point=shifted(b,[*cb,0])["frame"]["origin"]
    require(dist(ca,local(a,point)[:2])+ra<4*rb)
    first=projected.prism(slab(a,lo),True)
    second=projected.prism(slab(b,lo-z),True)
    cuts=second[second.index("  use side0"):]
    cuts=cuts.replace("side","otherSide").replace("  trim","  otherTrim")
    return Program(first[:-2]+cuts,first.tool,*first.additional.values(),
                   second.tool,*second.additional.values())
