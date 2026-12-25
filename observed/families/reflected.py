"""Complete turns from the opposite meridian, keeping axes and witness points."""
from math import tau

from families import analytic_edges, cap_turns, meridian_cuts, separated
from families.followup import require
from worker import source


def opposite(p):
    if "frame" in p and p["kind"] in ("torus", "revolve"):
        if p["kind"] == "revolve":
            require(p["angle"] == tau)
        f = p["frame"]
        return dict(p, frame=dict(f, x=[-v for v in f["x"]], y=[-v for v in f["y"]]))
    if "a" in p:
        return dict(p, **{key: opposite(p[key]) for key in ("a", "b") if key in p})
    return p


def check(text):
    if "ellipse(" in text and "polygon(" in text:
        meridian_cuts.check(text, left=True)
    else:
        cap_turns.check(text)


def render(req):
    op = req.get("op")
    base = req
    while "a" in base:
        base = base["a"]
    if base.get("kind") == "torus":
        text = analytic_edges.render(opposite(req))
    elif any(p.get("kind") == "revolve" and "arc" in p["profile"][0][0]
             for p in (base, req.get("b", {}))):
        text = separated.render(opposite(req))
    elif op in ("direct", "chamfer"):
        if op == "chamfer":
            f = req["feature"]
            require(f["act"] == op and len(f["points"]) == 1)
            text = meridian_cuts.bevel(req, left=True, equal=True)
        else:
            text = meridian_cuts.bevel(req, left=True)
    elif base.get("kind") == "cylinder" and op is None:
        text = source(base)
    else:
        text = cap_turns.render(req)
    check(text)
    return text
