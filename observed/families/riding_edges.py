"""Fillet the existing wall edge near a separate bore or rod."""
from math import hypot

from families.followup import EPS, require
from families.near_edges import check, on_face
from solids import local
from translate import num, vec
from worker import source


def render(req):
    if req.get("op") != "fillet":
        return source(req)
    stock, feature = req["a"], req["feature"]
    require(feature["act"] == "fillet" and feature["size"] > 0)
    point, = feature["points"]
    wall, tool = stock["a"], stock["b"]
    require(tool["kind"] == "cylinder")
    u, v, _ = local(tool, point)
    require(hypot(u, v) > tool["radius"] + EPS)
    bore = stock["op"] == "difference"
    if bore:
        require(wall["op"] == "union" and wall["a"]["kind"] == "box")
        require(on_face(wall["a"], point))
        wall = wall["b"]
    else:
        require(stock["op"] == "union")
    x, y, z = local(wall, point)
    require(abs(z) < EPS)
    if wall["kind"] == "box":
        w, d, _ = wall["size"]
        require(abs(x - (0 if bore else w)) < EPS and EPS < y < d - EPS)
    else:
        require(wall["kind"] == "cylinder" and abs(hypot(x, y) - wall["radius"]) < EPS)
    finish = "  finish = fillet(edges(near: " + vec(point) + ")," + num(feature["size"]) + ")\n"
    text = source(stock)[:-2] + finish + "}\n"
    check(text)
    return text
