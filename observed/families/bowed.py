"""Mixed line and quadratic walls, plus axis contacts on a parabolic turn."""
from math import cos, dist, pi, sin
import re

from families import imported, near_edges, quadratic
from families.contacts import AXES, append
from families.followup import add_tool, require
from families.separated import clip
from rounds import sweep
from split import POINT
from translate import num, place, vec
from worker import Program, append_cut, source


def check(text):
    if "  finish = " in text:
        m, = near_edges.FINISH.finditer(text)
        assert float(m[1])>0 and text.endswith(m[0]+"}\n")
        text = text[:m.start()]+"}\n"
    sequence = rf"line\({POINT}\),spline\(\[{POINT},{POINT}\]\),line\({POINT}\)"
    text = re.sub(rf"path\({POINT},{sequence}\)","circle(r:1,center:[0,0])",text)
    text = re.sub(r"axis:y,angle:(45|90|135) deg", "axis:y,at:0", text)
    quadratic.check(text)


def verify(text,tool=None):
    imported.check(text,tool,check)


def wall(p):
    (a,q,b,c), = p["profile"]
    curve = q["conic"]
    start,u = a["line"]
    v,end = b["line"]
    require(c["line"]==[end,start] and curve["a"]==u and curve["b"]==v and curve["w"]==1)
    mid = quadratic.path([(u,curve["apex"],v)])
    return "path("+vec(start)+",line("+vec(u)+")"+mid[len("path("+vec(u)):-1]+",line("+vec(end)+"))"


def turn(p,other=None,op=None,reverse=False):
    (line,q), = p["profile"]
    c = q["conic"]
    require(c["w"]==1 and line["line"]==[c["b"],c["a"]])
    section = quadratic.path([(c["a"],c["apex"],c["b"])])
    require(c["a"]==[c["b"][0],-c["b"][1]] and c["apex"][1]==0)
    bound = sum(map(abs,c["a"]+c["b"]+c["apex"]))
    return sector(p,section,bound,other,op,reverse)


def sector(p,section,bound,other=None,op=None,reverse=False):
    f = p["frame"]
    t = p["angle"]/2
    angle = {pi/4:45,pi/2:90,3*pi/4:135}[t]

    def partial(frame):
        # Two opposite sweeps from the bisector give the same sector
        # whichever sign convention applies to an individual angle.
        x = [cos(t)*a+sin(t)*b for a,b in zip(frame["x"],frame["y"])]
        y = [-sin(t)*a+cos(t)*b for a,b in zip(frame["x"],frame["y"])]
        g = dict(frame,x=x,y=y)
        text = sweep(dict(p,frame=g),section,True).replace(
            "axis:y,at:0",f"axis:y,angle:{angle} deg")
        return append(text,place(g["origin"],y,x),section,
                      "revolve({plan},axis:y,angle:"+str(angle)+" deg)")

    if reverse and op=="difference":
        tool = partial(dict(AXES,origin=[0,0,0]))
        return Program(imported.attach(source(other),p,tool),tool)
    text = partial(f)
    if op=="intersection":
        return clip(text,other,4*(bound+sum(other["size"])+dist(f["origin"],other["frame"]["origin"])))
    return add_tool(text,other,op=="difference") if op else text


def build(req):
    op = req.get("op")
    if op=="fillet":
        f = req["feature"]
        point, = f["points"]
        require(f["act"]=="fillet" and f["size"]>0)
        return build(req["a"])[:-2]+"  finish = fillet(edges(near: "+vec(point)+"),"+num(f["size"])+")\n}\n"
    if req.get("kind")=="revolve":
        return turn(req)
    if req.get("kind")=="extrude":
        return sweep(req,wall(req))
    if not op:
        return source(req)
    a,b = req["a"],req["b"]
    if a.get("kind")=="revolve":
        return turn(a,b,op)
    if b.get("kind")=="revolve":
        return turn(b,a,op,True)
    if op=="union":
        return add_tool(build(a),b,False)
    require(op=="difference" and b["op"]=="union")
    room,rod = b["a"],b["b"]
    f,h = room["frame"],room["height"]
    text = append_cut(source(a),place(f["origin"],f["z"],f["x"]),wall(room),h,-h)
    return add_tool(text,rod,True)


def render(req):
    text = build(req)
    verify(text,getattr(text,"tool",None))
    return text
