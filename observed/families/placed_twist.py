"""Join two whole-turn screw segments along the original spatial axis."""
from math import dist
import re

from families import twisted
from families.contacts import append
from families.followup import add_tool, require
from families.near_edges import NUMBER
from families.separated import clip
from solids import shifted
from translate import num, place
from worker import rules, source, validate


def frame(p):
    f = p["frame"]
    return place(f["origin"],f["z"],f["x"])


def build(p,q,op,reverse):
    height,n = twisted.straight(p)
    require(n==128)
    (edge,), = p["profile"]
    a = edge["arc"]
    require(a["radius"]==.5 and a["center"]==[1.5,0] and a["sweep"]==twisted.tau)
    region = rules.circle(a["radius"],*a["center"])
    subtract = reverse and op=="difference"
    text = source(q)[:-2] if subtract else 'partdown 2\npart "Twisted disc" {\n'
    text += "  frame spindle = "+frame(p)+"\n}\n"
    action = "cut" if subtract else "sweep"
    for z in (0,height/2):
        plane = frame(shifted(p,[0,0,z]))
        text = append(text,plane,region,action+"({plan},along:helix(pitch:"+
                      num(height/n)+",turns:64,about:spindle))")
    if op=="intersection":
        reach = height+3+sum(q["size"])+dist(q["frame"]["origin"],p["frame"]["origin"])
        return clip(text,q,2*reach)
    if op and not subtract:
        return add_tool(text,q,op=="difference")
    return text


def check(text):
    header = r"  frame spindle = (place\(.*\))\n"
    axis, = re.findall(header,text)
    rules.frame(axis)
    action = rf"(cut|sweep)\(plan(\d+),along:helix\(pitch:({NUMBER}),turns:64,about:spindle\)\)"
    matches = re.findall(action,text)
    assert len(matches)==2 and matches[0][0]==matches[1][0] and matches[0][2]==matches[1][2]
    for op,i,pitch in matches:
        assert float(pitch)>0 and f"  body{i} = {op}(plan{i}," in text
        assert f"  sketch plan{i} on place(" in text
    validate(re.sub(action,r"extrude(plan\2,1)",re.sub(header,"",text)))


def render(req):
    if req.get("kind")=="sweep_path":
        text = build(req,None,None,False)
    else:
        reverse = req["b"]["kind"]=="sweep_path"
        p,q = (req["b"],req["a"]) if reverse else (req["a"],req["b"])
        require(req["op"] in ("difference","intersection","union") and q["kind"]=="box")
        text = build(p,q,req["op"],reverse)
    check(text)
    return text
