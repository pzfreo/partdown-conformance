"""One rolling fillet across a tangent transition or up to a tangency."""
from families.extensions import contains
from families.followup import EPS, require
from families.near_edges import check, on_face
from solids import local
from translate import num, vec
from worker import source


def margins(box, point):
    require(box["kind"] == "box")
    return min(min(x, width - x) for x, width in zip(local(box, point), box["size"]))


def witness(stock, point):
    a, b = stock["a"], stock["b"]
    if a["kind"] == "extrude":
        require(stock["op"] in ("difference", "union") and b["kind"] == "cylinder")
        x, y, z = local(a, point)
        loop, = a["profile"]
        require(EPS < z < a["height"] - EPS)
        require(sum(contains(edge, (x, y)) for edge in loop) == 1)
        require(on_face(b, point))
    else:
        require(stock["op"] in ("difference", "intersection") and b["op"] == "union")
        require(margins(a, point) > EPS)
        for side in (b["a"], b["b"]):
            require(side["op"] == "union" and side["a"]["kind"] == "cylinder")
            require(on_face(side["a"], point) and margins(side["b"], point) < -EPS)


def render(req):
    if req.get("op") != "fillet":
        return source(req)
    stock, feature = req["a"], req["feature"]
    require(feature["act"] == "fillet" and feature["size"] > 0)
    point, = feature["points"]
    witness(stock, point)
    finish = "  finish = fillet(edges(near: " + vec(point) + ")," + num(feature["size"]) + ")\n"
    text = source(stock)[:-2] + finish + "}\n"
    check(text)
    return text
