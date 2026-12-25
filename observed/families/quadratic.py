"""Equal-chord, three-point interpolation for symmetric quadratic spans only."""
from math import dist, hypot, tau
import re

from families.contacts import append
from families.followup import add_tool, require
from families.separated import clip
from rounds import sweep
from split import POINT
from translate import place, vec
from worker import append_cut, source, validate


def check(text):
    segment = rf"spline\(\[{POINT},{POINT}\]\)"
    curve = rf"path\({POINT}(?:,{segment})+\)"
    # Only a closed sequence of whole span commands can bypass the line/arc grammar.
    validate(re.sub(curve, "circle(r:1,center:[0,0])", text))


def mean(a,b):
    return [(x+y)/2 for x,y in zip(a,b)]


def path(spans):
    start = spans[0][0]
    parts = [vec(start)]
    last = start
    for a,c,b in spans:
        require(dist(last,a)<1e-12 and abs(dist(a,c)-dist(b,c))<1e-12)
        # de Casteljau at 1/2. Distinct equal chords give the half parameter.
        m = mean(mean(a,c),mean(c,b))
        parts.append("spline(["+vec(m)+","+vec(b)+"])")
        last = b
    return "path("+",".join(parts)+")"


def section(p):
    loop, = p["profile"]
    if len(loop)==2:
        q = loop[0]["conic"]
        require(q["w"]==1 and loop[1]["line"]==[q["b"],q["a"]])
        spans = [(q["a"],q["apex"],q["b"])]
    else:
        e, = loop
        q = e["spline"]
        pts = q["ctrl"]
        require(q["degree"]==2 and pts[:2]==pts[-2:])
        require(q["knots"]==list(range(len(pts)+3)))
        spans = [(mean(a,b),b,mean(b,c)) for a,b,c in zip(pts,pts[1:],pts[2:])]
    return path(spans),max(hypot(*v) for span in spans for v in span)


def build(req):
    op = req.get("op")
    reverse = False
    if op:
        require(op in ("union","difference","intersection"))
        reverse = req["a"]["kind"]=="box"
        p,other = (req["b"],req["a"]) if reverse else (req["a"],req["b"])
        require(other["kind"]=="box")
    elif req["kind"]=="box":
        return source(req)
    else:
        p = req
    r,bound = section(p)
    f = p["frame"]
    turn = p["kind"]=="revolve"
    require(p.get("angle",tau)==tau)
    if reverse and op=="difference":
        if turn:
            plane = place(f["origin"],[-v for v in f["y"]],f["x"])
            return append(source(other),plane,r,"cut({plan},axis:y,at:0)")
        plane = place(f["origin"],f["z"],f["x"])
        return append_cut(source(other),plane,r,p["height"],-p["height"])
    text = sweep(p,r,turn)
    if op=="intersection":
        limit = 4*(bound+p.get("height",0)+sum(other["size"])+dist(f["origin"],other["frame"]["origin"]))
        return clip(text,other,limit)
    return add_tool(text,other,op=="difference") if op else text


def render(req):
    text = build(req)
    check(text)
    return text
