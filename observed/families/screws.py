"""Construct positive-rise screws with the publicly observed helical cut."""
from math import dist, floor, tau
import re

from families.contacts import AXES, append
from families.followup import add_tool, require
from families.pivot import path
from families.separated import clip
from rounds import sweep
from translate import num
from worker import rules, source, validate

FRAME = "  frame spindle = place(origin:[0,0,0],z:[0,0,1],x:[1,0,0])"
REVERSE = "  frame descending = place(origin:[0,0,0],z:[0,0,-1],x:[1,0,0])"
NUMBER = r"([0-9]+(?:\.[0-9]+)?)"
CUT = re.compile(r"  body(\d+) = cut\(plan\1,along:helix\(pitch:" + NUMBER +
                 ",turns:" + NUMBER + r",about:(spindle|descending)\)\)")


def validate_screw(text):
    # Only the witnessed, positive-pitch named-frame cut is added to the
    # existing vocabulary. All sketches and other operations go through it.
    lines = []
    seen = cuts = 0
    descending = False
    for line in text.splitlines():
        if line == FRAME:
            seen += 1
        elif line == REVERSE:
            assert not descending
            descending = True
        elif m := CUT.fullmatch(line):
            assert m[4]=="spindle" or descending
            assert seen == 1 and float(m[2]) > 0 and float(m[3]) > 0
            assert any(s.startswith(f"  sketch plan{m[1]} on xz(0) {{") for s in lines)
            # The general sketch validator requires a following action.
            # Check only its sketch grammar here. CUT checks the actual action.
            lines.append(f"  body{m[1]} = cut(plan{m[1]},depth:1)")
            cuts += 1
        else:
            lines.append(line)
    assert seen == int(cuts > 0)
    validate("\n".join(lines)+"\n")


def screw(p, other=None, op=None, reverse=False):
    require(p["frame"] == dict(AXES, origin=[0,0,0]))
    edges, = p["profile"]
    pitch = tau*p["rise"]
    turns = p["angle"]/tau
    require(turns > 1)
    if len(edges) == 1:
        arc = edges[0]["arc"]
        x,y = arc["center"]
        r = arc["radius"]
        require(arc["sweep"]==tau and x>r>0 and pitch>2*r)
        u,v = x-r,x+r
        lo,hi = y-r,y+r
        positive = rules.circle(r,x,y)
        gap = path([u,y],[v,y,x,hi],[v,y+pitch],[u,y+pitch,x,lo+pitch])
        below = lambda z: path([u,y+z],[v,y+z,x,lo+z],[v,y+z-2*pitch],[u,y+z-2*pitch])
        above = lambda z: path([u,y+z],[v,y+z,x,hi+z],[v,y+z+2*pitch],[u,y+z+2*pitch])
    else:
        require(len(edges)==4)
        (u,lo),(v,_),(_,hi),_ = [e["line"][0] for e in edges]
        pts = [[u,lo],[v,lo],[v,hi],[u,hi]]
        require(0<u<v and 0<hi-lo<pitch and
                [e["line"] for e in edges]==[[pts[i-1],pts[i]] for i in (1,2,3,0)])
        def slab(a,b,extra=0.5):
            return rules.rect(v-u+2*extra,b-a,(u+v)/2,(a+b)/2)
        positive = slab(lo,hi,0)
        gap = slab(hi,lo+pitch)
        below = lambda z: slab(lo+z-2*pitch,lo+z)
        above = lambda z: slab(hi+z,hi+z+2*pitch)

    def remove(text,region,length,descending=False):
        if FRAME not in text:
            text = text[:-2]+FRAME+"\n}\n"
        if descending and REVERSE not in text:
            text = text[:-2]+REVERSE+"\n}\n"
        axis = "descending" if descending else "spindle"
        return append(text,"xz(0)",region,"cut({plan},along:helix(pitch:"+num(pitch)+
                      ",turns:"+num(length)+",about:"+axis+"))")

    if reverse and op=="difference":
        return remove(source(other),positive,turns)
    top = hi+pitch*turns
    blank = dict(height=top-lo,frame=dict(AXES,origin=[0,0,lo]))
    text = sweep(blank,(rules.circle(v,0,0),"-",rules.circle(u,0,0)))
    if len(edges)==1 and turns>=2:
        # Across a full pitch the two extremal radii of the circular gap
        # would touch the next coil. Divide at the mid-height plane.
        mid = y+pitch/2
        lower = path([u,y],[v,y,x,hi],[v,mid],[u,mid])
        upper = path([u,mid],[v,mid],[v,y+pitch],[u,y+pitch,x,lo+pitch])
        text = remove(text,lower,turns-1)
        text = remove(text,upper,turns-1)
    else:
        text = remove(text,gap,turns-1)
    # At a fixed azimuth the first turn starts at z=pitch*azimuth/tau.
    # The last ends one turn lower after crossing the terminal angle.
    # Start both directions on XZ, reversing rotation and rise together.
    n = floor(turns)
    fraction = turns-n
    require(0<fraction<1)
    text = remove(text,below(0),0.5)
    text = remove(text,below(pitch),0.5,True)
    text = remove(text,above(n*pitch),fraction)
    text = remove(text,above(n*pitch),1-fraction,True)
    if other is None:
        return text
    if op=="intersection":
        reach = 2*(top+v+dist([0,0,0],other["frame"]["origin"])+1)
        return clip(text,other,reach)
    return add_tool(text,other,op=="difference")


def render(req):
    op = req.get("op")
    if req.get("kind")=="screw":
        text = screw(req)
    elif op in ("union","intersection","difference") and req["a"].get("kind")=="screw":
        text = screw(req["a"],req["b"],op)
    elif op in ("union","intersection","difference") and req["b"].get("kind")=="screw":
        text = screw(req["b"],req["a"],op,True)
    else:
        text = source(req)
    validate_screw(text)
    return text
