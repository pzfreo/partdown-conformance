"""A single edge witness, using the public Partdown 2 near selector."""
import re
from math import hypot

from families.followup import EPS, require
from solids import local
from translate import num, vec
from worker import source, validate

NUMBER = r"-?\d+(?:\.\d+)?"
FINISH = re.compile(r"  finish = fillet\(edges\(near: \[" +
                    ",".join([NUMBER]*3) + r"\]\),(" + NUMBER + r")\)\n")


def check(text):
    if "  finish = " in text:
        match = FINISH.search(text)
        assert match and float(match[1]) > 0 and text.count("  finish = ") == 1
        text = text[:match.start()]+text[match.end():]
    validate(text)


def on_face(p, point):
    x,y,z = local(p,point)
    if p["kind"] == "box":
        w,d,h = p["size"]
        return 0 < x < w and 0 < y < d and min(abs(z),abs(z-h)) < EPS
    if p["kind"] == "cylinder":
        return 0 < z < p["height"] and abs(hypot(x,y)-p["radius"]) < EPS
    return False


def render(req):
    if req.get("op")!="fillet":
        return source(req)
    f = req["feature"]
    require(f["act"]=="fillet" and len(f["points"])==1 and f["size"]>0)
    base = req["a"]
    require(base.get("op") in ("union","difference"))
    require(all(on_face(base[k],f["points"][0]) for k in ("a","b")))
    text = source(base)
    finish = "  finish = fillet(edges(near: "+vec(f["points"][0])+"),"+num(f["size"])+")\n"
    result = text[:-2]+finish+"}\n"
    check(result)
    return result
