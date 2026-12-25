"""Carry an oblique conical loft or a trimmed thread in its own coordinates."""
from math import hypot, tau
import re

from families import imported, screws
from families.affine_round import axes
from families.contacts import AXES
from families.followup import require
from families.loft_tools import check as loft_check
from families.near_edges import NUMBER
from families.polyhedron import unit
from rewrite import cross
from rounds import sweep
from solids import dot, local
from translate import num, vec
from worker import Program, rules, source


def cone(req):
    if req["op"]=="transform":
        matrix = req["matrix"]
    else:
        require(req["action"]=="affine")
        matrix = [req["values"][i:i+4] for i in range(0,12,4)]
    stock = req["a"]
    require(stock["kind"]=="cone")
    f = stock["frame"]
    o = [dot(row[:3],f["origin"])+row[3] for row in matrix]
    u,v,w = [[dot(row[:3],f[k]) for row in matrix] for k in "xyz"]
    z = unit(cross(u,v))
    if dot(z,w)<0:
        z = [-c for c in z]
    x,a,b = axes(u,v)
    y = cross(z,x)
    pose = dict(frame=dict(origin=o,x=x,y=y,z=z))
    h = stock["height"]
    dx,dy,dz = [h*dot(w,k) for k in (x,y,z)]
    r,s = stock["bottom"],stock["top"]
    require(min(dz,a,b,r,s)>0)
    reach = h*hypot(*w)+max(a,b)*max(r,s)+2
    body = source(imported.box(pose["frame"], reach))
    tool = source(imported.box(dict(AXES,origin=[0,0,0]), 2*reach))[:-2]
    for i,(t,p,q,d) in enumerate([(r,0,0,0),(s,dx,dy,dz)],1):
        shape = f"ellipse({num(2*a*t)},{num(2*b*t)},center:{vec([p,q])})"
        tool += "\n".join(rules.sketch(i,"xy",d,shape))+"\n"
    tool += "  loftCut = cut(loft: [plan1,plan2])\n}\n"
    return Program(imported.attach(body,pose,tool),tool)


def check(text,tool=None):
    if tool and "ellipse(" in tool:
        pattern = rf"ellipse\(({NUMBER}),({NUMBER}),center:\[({NUMBER}),({NUMBER})\]\)"
        matches = re.findall(pattern,tool)
        assert len(matches)==2 and all(min(float(a),float(b))>0 for a,b,_,_ in matches)
        # Verify original attachment digest first, then check the XY socket
        # vocabulary independently of the two validated ellipse literals.
        def validate_socket(t):
            loft_check(re.sub(pattern,"circle(r:1,center:[0,0])",t))
        imported.check(text,tool,validate_socket)
    else:
        imported.check(text,tool)


def thread(core,ridge):
    helix,slab = ridge["a"],ridge["b"]
    require(slab["kind"]=="cylinder" and helix["kind"]=="screw")
    require(core["angle"]==tau)
    sf,cf = slab["frame"],core["frame"]
    x,y,z = local(core,sf["origin"])
    require(hypot(x,y)<1e-10 and sf["z"]==cf["z"])
    band = rules.rect(slab["radius"],slab["height"],slab["radius"]/2,z+slab["height"]/2)
    stock = sweep(core,(screws.stock_region(core),"&",band),True)
    tool = imported.screw(helix,slab,"intersection",False).tool
    return Program(imported.attach(stock,helix,tool),tool)


def render(req):
    op = req.get("op")
    kind = req.get("kind")
    if op in ("direct","transform"):
        text = cone(req)
    elif kind=="screw" or (op and any(req[k].get("kind")=="screw" for k in ("a","b"))):
        return imported.render(req)
    elif op=="intersection" and any(req[k].get("kind")=="revolve" for k in ("a","b")):
        a,b = req["a"],req["b"]
        text = thread(a,b) if a.get("kind")=="revolve" else thread(b,a)
    else:
        text = screws.fastener(req)
    check(text,getattr(text,"tool",None))
    return text
