"""Revolve a specified half of an ellipse in the supplied meridian frame."""
from math import sqrt, tau
import re

from families.contacts import append
from families.followup import add_tool, require
from families.near_edges import NUMBER
from rounds import sweep
from translate import num, place
from worker import source, validate


def half_oval(p, left=False):
    require(p["kind"]=="revolve" and p["angle"]==tau)
    (bottom,top,chord), = p["profile"]
    b,t = bottom["conic"],top["conic"]
    a,c = b["b"][0],t["b"][1]
    require(a>0 and c>0 and b["w"]==t["w"]==sqrt(0.5))
    require(b["a"]==[0,-c] and b["apex"]==[a,-c] and b["b"]==[a,0])
    require(t["a"]==[a,0] and t["apex"]==[a,c] and t["b"]==[0,c])
    require(chord["line"]==[[0,c],[0,-c]])
    return (f"ellipse({num(2*a)},{num(2*c)},center:[0,0])", "&",
            f"rect({num(2*a)},{num(4*c)},center:[{num(-a if left else a)},0])")


def check(text, left=False):
    n = NUMBER
    for i in (0,1):
        expr = (rf"    r{i}_0 = ellipse\(({n}),({n}),center:\[0,0\]\)\n"
                rf"    r{i}_1 = rect\(({n}),({n}),center:\[({n}),0\]\)\n"
                rf"    r{i}_2 = r{i}_0 & r{i}_1\n")
        m = re.search(expr,text)
        if m:
            w,h,u,v,x = map(float,m.groups())
            assert w==u==2*(-x if left else x) and 2*h==v and min(w,h)>0
            assert re.match(rf"  }}\n  body{i} = (?:cut|revolve)\(plan{i},axis:y,at:0",text[m.end():])
            text = text[:m.start()]+text[m.end():]
    assert "&" not in text
    validate(text)


def render(req, left=False):
    op = req.get("op")
    if op is None:
        if req["kind"]=="box":
            return source(req)
        text = sweep(req,half_oval(req, left),True)
    else:
        require(op in ("union","intersection","difference"))
        a,b = req["a"],req["b"]
        if b["kind"]=="box" and op=="intersection":
            a,b = b,a
        text = render(a, left)
        if b["kind"]=="box":
            text = add_tool(text,b,op=="difference")
        else:
            f = b["frame"]
            support = place(f["origin"],[-v for v in f["y"]],f["x"])
            command = {"union":"revolve({plan},axis:y,at:0)",
                       "intersection":"cut({plan},axis:y,at:0,outside:true)",
                       "difference":"cut({plan},axis:y,at:0)"}[op]
            text = append(text,support,half_oval(b, left),command)
    check(text, left)
    return text
