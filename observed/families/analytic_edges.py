"""Single equal treatment at a witnessed intersection of two analytic faces."""
from math import hypot

from families.followup import EPS, require
from families.near_edges import check as check_fillet, on_face
from solids import local
from translate import num, vec
from worker import source


def check(text):
    # Same near selector and single scalar as the verified round 52 chamfer.
    check_fillet(text.replace("  finish = chamfer(edges(near:", "  finish = fillet(edges(near:"))


def contains(p, point):
    kind = p["kind"]
    if kind in ("box", "cylinder"):
        return on_face(p, point)
    x, y, z = local(p, point)
    r = hypot(x, y)
    if kind == "sphere":
        return abs(hypot(r, z) - p["radius"]) < EPS
    if kind == "torus":
        return (p["major"] > p["minor"] > 0 and
                abs(hypot(r - p["major"], z) - p["minor"]) < EPS)
    if kind == "cone" and 0 < z < p["height"]:
        radius = p["bottom"] + (p["top"] - p["bottom"]) * z / p["height"]
        return radius > 0 and abs(r - radius) < EPS
    return False


def render(req):
    op = req.get("op")
    if op not in ("fillet", "chamfer"):
        return source(req)
    stock, feature = req["a"], req["feature"]
    require(stock.get("op") in ("union", "difference"))
    require(feature["act"] == op and feature["size"] > 0)
    point, = feature["points"]
    require(all(contains(stock[k], point) for k in ("a", "b")))
    edge = "edges(near: " + vec(point) + ")"
    text = source(stock)[:-2] + f"  finish = {op}({edge},{num(feature['size'])})\n}}\n"
    check(text)
    return text
