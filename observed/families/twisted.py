"""Sections normal to a straight twist axis, attached by a local helix tool."""
from math import dist, hypot, tau
import re

from families import imported, screws
from families.contacts import AXES, append
from families.followup import add_tool, require
from families.near_edges import NUMBER
from translate import num
from worker import Program, rules, source, validate


def straight(p):
    path = p["path"]
    h = path["ctrl"][-1][2]
    require(path["degree"]==3 and path["knots"]==[0]*4+[1]*4)
    require(len(path["ctrl"])==4 and h>0)
    for i,a in enumerate(path["ctrl"]):
        require(dist(a,[0,0,i*h/3])<1e-12)
    require(p["twist"]>0,"left-handed normal sweep requires independent evidence")
    return h,p["twist"]/tau


def check(text,tool=None):
    if tool is None and screws.FRAME in text and " = sweep(" not in text:
        return screws.validate_screw(text)
    if " = sweep(" in text:
        from families.knurls import check as check_band
        return check_band(text)
    def validate_twist(t):
        if "along:helix" not in t:
            return validate(t)
        assert t.count(screws.FRAME)==1 and 1<=t.count("along:helix")<=2
        t = t.replace(screws.FRAME+"\n","")
        call = rf"(cut|sweep)\(plan([012]),along:helix\(pitch:({NUMBER}),turns:({NUMBER}),about:spindle\)\)"
        def verify(m):
            assert float(m[3])>0 and float(m[4])>0
            assert f"  sketch plan{m[2]} on xy(" in t
            return f"extrude(plan{m[2]},1)"
        validate(re.sub(call,verify,t))
    imported.check(text,tool,validate_twist)


def action(p,region,base=None):
    h,n = straight(p)
    call = "cut" if base else "sweep"
    text = base or 'partdown 2\npart "Normal sweep" {\n}\n'
    text = text[:-2]+screws.FRAME+"\n}\n"
    return append(text,"xy(0)",region,call+"({plan},along:helix(pitch:"+num(h/n)+
                  ",turns:"+num(n)+",about:spindle))")


def twist(p,other=None,op=None,reverse=False):
    h,n = straight(p)
    outer,*holes = p["profile"]
    if len(outer)>1:
        require(all("line" in e or "arc" in e for e in outer),
                "weighted tooth flanks need exact conic support")
        require(False,"noncircular profile needs a separate sweep rule")
    a = outer[0]["arc"]
    require(not holes and a["sweep"]==tau and a["radius"]>0)
    region = rules.circle(a["radius"],*a["center"])
    reach = h+hypot(*a["center"])+a["radius"]+2
    if op:
        require(other["kind"]=="box")
        reach += dist(other["frame"]["origin"],p["frame"]["origin"])+sum(other["size"])
    if reverse and op=="difference":
        tool = action(p,region)
        return Program(imported.attach(source(other),p,tool),tool)
    blank = imported.box(dict(AXES,origin=[0,0,0]),2*reach)
    tool = action(p,region,source(blank))
    stock = other if op=="intersection" else imported.box(p["frame"],reach)
    text = imported.attach(source(stock),p,tool)
    if op in ("difference","union"):
        text = add_tool(text,other,op=="difference")
    return Program(text,tool)


def contains_band(p):
    if p.get("kind")=="sweep_path":
        return len(p["profile"])==2
    return any(contains_band(p[k]) for k in ("a","b") if k in p)


def render(req):
    if contains_band(req):
        from families.knurls import build
        text = build(req)
        check(text)
        return text
    op = req.get("op")
    if req.get("kind")=="sweep_path":
        text = twist(req)
    elif op and req["a"].get("kind")=="sweep_path":
        text = twist(req["a"],req["b"],op)
    elif op and req["b"].get("kind")=="sweep_path":
        text = twist(req["b"],req["a"],op,True)
    else:
        text = screws.fastener(req)
    check(text,getattr(text,"tool",None))
    return text
