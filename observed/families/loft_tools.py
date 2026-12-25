"""Homothetic lofts clipped by independent stock in an arbitrary pose."""
from math import dist, hypot

from families import imported
from families.contacts import AXES
from families.followup import add_tool, require
from families.separated import clip
from translate import loop
from worker import Program, rules, source, validate


def sections(p):
    lower, = p["profile"]
    upper, = p["top"]
    require(len(lower)==len(upper) and all(a.keys()==b.keys() for a,b in zip(lower,upper)))
    # Use the same cyclic shift and implicit last line for both profiles.
    k = next(i for i,e in enumerate(lower) if "line" in e)
    return [loop(edges[k+1:]+edges[:k]) for edges in [lower,upper]]


def cut(text, p):
    n = text.count("  sketch ")
    lines = text.splitlines()[:-1]
    for i,region in enumerate(sections(p)):
        lines.extend(rules.sketch(n+i,"xy",i*p["height"],region))
    lines.append(f"  loftCut = cut(loft: [plan{n},plan{n+1}])")
    return "\n".join([*lines,"}",""])


def check(text, tool=None):
    def checked(t):
        end = "  loftCut = cut(loft: [plan1,plan2])\n}\n"
        if t.endswith(end):
            assert t.count("  sketch ")==3 and t.count(" on xy(")>=2
            t = t[:-len(end)]+"}\n"
        validate(t)
    imported.check(text,tool,checked)


def loft(p,q=None,op=None,reverse=False):
    if reverse and op=="difference":
        require(p["frame"]==dict(AXES,origin=[0,0,0]))
        return cut(source(q),p)
    h = p["height"]
    require(h>0)
    def bound(e):
        if "line" in e:
            return max(hypot(*pt) for pt in e["line"])
        a = e["arc"]
        return hypot(*a["center"])+a["radius"]
    span = max(bound(e) for edges in p["profile"]+p["top"] for e in edges)
    reach = h+span+2
    stock = imported.box(p["frame"],reach)
    tool = cut(source(imported.box(dict(AXES,origin=[0,0,0]),2*reach)),p)
    text = imported.attach(source(stock),p,tool)
    if op=="intersection":
        reach += dist(q["frame"]["origin"],p["frame"]["origin"])
        reach += sum(q.get("size",[]))+q.get("height",0)+q.get("radius",0)
        text = clip(text,q,4*reach)
    elif op in ("union","difference"):
        text = add_tool(text,q,op=="difference")
    return Program(text,tool)


def render(req):
    op = req.get("op")
    if req.get("kind")=="loft":
        text = loft(req)
    elif op in ("difference","intersection","union"):
        reverse = req["b"].get("kind")=="loft"
        p,q = (req["b"],req["a"]) if reverse else (req["a"],req["b"])
        require(p["kind"]=="loft")
        text = loft(p,q,op,reverse)
    else:
        text = source(req)
    check(text,getattr(text,"tool",None))
    return text
