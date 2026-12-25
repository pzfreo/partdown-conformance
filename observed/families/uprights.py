"""Two mutual cylindrical trims followed by a witnessed upright fillet."""
from math import asin, cos, dist, pi, sin

from families import creases, near_edges
from families.contacts import append, corner
from families.followup import EPS, require
from families.pivot import path
from rounds import sweep
from translate import num, place, vec
from worker import append_cut, rules, source


def leaning(room, feature=None):
    tool = room["b"] if room["op"]=="difference" else room
    a,b = tool["a"],tool["b"]
    s,_,c = a["frame"]["z"]
    t = s/c
    require(tool["op"]=="intersection" and a["size"]==[60]*3 and b["size"]==[34,24,14])
    require(c>.99 and abs(t)<.11 and a["frame"]["y"]==[0,1,0] and
            dist(a["frame"]["origin"],[-10*s,0,-10*c])<EPS and
            b["frame"]==dict(origin=[-10,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1]))
    if feature:
        r = feature["size"]
        u,v = sorted(feature["points"])
        require(r==2 and u[0]==v[1]==u[2]==v[2]==0 and 2<u[1]<20 and 2<v[0]<20)
        d = r*(1+s)/c
        angle = -3*pi/4-asin(s)/2
        start = [[d,0],[d*s,d*c,d+r*cos(angle),r+r*sin(angle)]]
    else:
        start = [[0,0]]
    vertices = [*start,[14*t,14],[24,14],[24,0]]
    section = path(*vertices) if feature else rules.outline(
        [tuple(rules.D(str(x)) for x in v) for v in vertices])
    if room is tool:
        return sweep(dict(frame=dict(origin=[0,24,0],x=[1,0,0],z=[0,-1,0]),height=24),section)
    stock = room["a"]
    require(stock["size"]==[24,24,14] and stock["frame"]["origin"]==[-4]*3)
    text = append_cut(source(stock),place([0,0,0],[0,-1,0],[1,0,0]),section,24)
    if feature:
        text = append(text,place([-4,0,0],[1,0,0],[0,1,0]),corner(r),"extrude({plan},24)")
    return text


def render(req):
    op = req.get("op")
    if op=="fillet" and req["a"].get("op")=="fillet":
        last = req["feature"]
        pt, = last["points"]
        require(last["act"]=="fillet" and 0<last["size"]<req["a"]["feature"]["size"])
        text = render(req["a"])[:-2]+f"  finish = fillet(edges(near: {vec(pt)}),{num(last['size'])})\n}}\n"
    elif op=="intersection":
        text = leaning(req)
    elif op=="difference" and req["b"].get("op")=="intersection":
        text = leaning(req)
    elif op=="fillet" and req["a"].get("b",{}).get("op")=="intersection":
        text = leaning(req["a"],req["feature"])
    elif op=="fillet":
        text = creases.render(req)
    else:
        text = source(req)
    near_edges.check(text)
    return text
