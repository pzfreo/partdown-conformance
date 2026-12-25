"""Join two whole-turn screw segments along the original spatial axis."""
from math import dist
import os
import re

from families import twisted
from families.contacts import append
from families.followup import add_tool, require
from families.near_edges import NUMBER
from families.separated import clip
from solids import local, shifted
from translate import num, place
from worker import rules, source, validate


def frame(p):
    f = p["frame"]
    return place(f["origin"],f["z"],f["x"])


def build(p,q,op,reverse,single=False):
    height,n = twisted.straight(p)
    contained = single or os.getenv("PARTDOWN_CONTAINED_TWIST")=="1"
    require(n==128 or (contained and n in (4,16,64)))
    (edge,), = p["profile"]
    a = edge["arc"]
    require(a["radius"]==.5 and a["center"]==[1.5,0] and a["sweep"]==twisted.tau)
    region = rules.circle(a["radius"],*a["center"])
    if contained and op in ("intersection","union"):
        # The transverse disk lies in a cylinder of radius 1.5+0.5.
        # Check both endpoints in the actual box frame, including moved requests.
        for z in (0,height):
            axis = local(q,shifted(p,[0,0,z])["frame"]["origin"])
            for j,key in enumerate("xyz"):
                direction = q["frame"][key]
                projection = [sum(x*y for x,y in zip(direction,p["frame"][u])) for u in "xy"]
                reach = 2*dist(projection,[0,0])
                require(reach<axis[j]<q["size"][j]-reach)
        if op=="union":
            return source(q)
        op=None
    subtract = reverse and op=="difference"
    text = source(q)[:-2] if subtract else 'partdown 2\npart "Twisted disc" {\n'
    text += "  frame spindle = "+frame(p)+"\n}\n"
    action = "cut" if subtract else "sweep"
    if single:
        require(n==128 and height==10)
    turns = int(n) if single else min(int(n),64)
    for z in ([0,height/2] if n==128 and not single else [0]):
        plane = frame(shifted(p,[0,0,z]))
        text = append(text,plane,region,action+"({plan},along:helix(pitch:"+
                      num(height/n)+f",turns:{turns},about:spindle))")
    if op=="intersection":
        reach = height+3+sum(q["size"])+dist(q["frame"]["origin"],p["frame"]["origin"])
        return clip(text,q,2*reach)
    if op and not subtract:
        return add_tool(text,q,op=="difference")
    return text


def check(text,contained=False,single=False):
    if contained and "along:helix" not in text:
        validate(text)
        return
    header = r"  frame spindle = (place\(.*\))\n"
    axis, = re.findall(header,text)
    rules.frame(axis)
    turns = "(?:4|16|64)" if contained else "64"
    if single:
        turns = "128"
    action = rf"(cut|sweep)\(plan(\d+),along:helix\(pitch:({NUMBER}),turns:{turns},about:spindle\)\)"
    matches = re.findall(action,text)
    if single:
        assert contained and len(matches)==text.count("along:helix")==1
        assert float(matches[0][2])==10/128
    elif contained and len(matches)==1:
        turn, = re.findall(r"turns:(4|16|64),",text)
        assert float(matches[0][2])==10/int(turn)
    else:
        assert len(matches)==2 and text.count("turns:64,")==2 and matches[0][0]==matches[1][0] and matches[0][2]==matches[1][2]
        if contained:
            assert float(matches[0][2])==10/128
    for op,i,pitch in matches:
        assert float(pitch)>0 and f"  body{i} = {op}(plan{i}," in text
        assert f"  sketch plan{i} on place(" in text
    validate(re.sub(action,r"extrude(plan\2,1)",re.sub(header,"",text)))


def render(req,single=False):
    if req.get("kind")=="sweep_path":
        text = build(req,None,None,False,single)
    else:
        reverse = req["b"]["kind"]=="sweep_path"
        p,q = (req["b"],req["a"]) if reverse else (req["a"],req["b"])
        require(req["op"] in ("difference","intersection","union") and q["kind"]=="box")
        text = build(p,q,req["op"],reverse,single)
    check(text,single or os.getenv("PARTDOWN_CONTAINED_TWIST")=="1",single)
    return text
