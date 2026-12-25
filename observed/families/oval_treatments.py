"""Elliptical end chamfers and single-loop junctions with a plate."""
import re

from families.contacts import append
from families.followup import EPS, require
from families.near_edges import NUMBER
from families.oval_loops import check as check_stock, prism
from rounds import sweep
from solids import local
from translate import num, place, vec
from worker import append_cut, source

POINT = r"near: \[" + ",".join([NUMBER] * 3) + r"\]"
FINISH = re.compile(
    r"  finish = (fillet|chamfer)\(edges\((body0\.end,body0\.sides|"
    + POINT + r")\),(" + NUMBER + r")\)\n}\n\Z"
)


def check(text):
    if "  finish = " in text:
        finish, = FINISH.finditer(text)
        assert float(finish[3]) > 0
        text = text[:finish.start()] + "}\n"
        if finish[2].startswith("near:"):
            assert "r1_0 = ellipse(" in text and text.count("  sketch ") == 2
        else:
            assert finish[1] == "chamfer" and "r0_0 = ellipse(" in text
            assert text.count("  sketch ") == 1
    check_stock(text)


def blank(req):
    op = req.get("op")
    if op in ("union", "difference"):
        plate, tool = req["a"], req["b"]
        require(plate["kind"] == "box" and tool["kind"] == "extrude")
        _, _, _, oval = prism(tool)
        f, h = tool["frame"], tool["height"]
        plane = place(f["origin"], f["z"], f["x"])
        if op == "union":
            return append(source(plate), plane, oval, "extrude({plan}," + num(h) + ")")
        return append_cut(source(plate), plane, oval, h, -h)
    if req.get("kind") == "extrude":
        return sweep(req, prism(req)[3])
    return source(req)


def render(req):
    act = req.get("op")
    if act not in ("fillet", "chamfer"):
        text = blank(req)
        check(text)
        return text
    stock, f = req["a"], req["feature"]
    point, = f["points"]
    size = f["size"]
    require(f["act"] == act and size > 0)
    joined = stock.get("op") in ("union", "difference")
    tool = stock["b"] if joined else stock
    _, a, b, _ = prism(tool)
    x, y, z = local(tool, point)
    require(abs((x/a)**2 + (y/b)**2 - 1) < EPS)
    if joined:
        # Distinguish the plate's upper contact from either free rim.
        plate = stock["a"]
        u, v, w = local(plate, point)
        length, width, height = plate["size"]
        require(0 < u < length and 0 < v < width and abs(w-height) < EPS)
        if stock["op"] == "union":
            require(abs(z) < EPS)
        else:
            require(0 < z < tool["height"])
        edges = "near: " + vec(point)
    else:
        require(act == "chamfer" and abs(z-tool["height"]) < EPS)
        require(size <= min(a,b)**2 / max(a,b) and size < tool["height"])
        edges = "body0.end,body0.sides"
    text = blank(stock)[:-2] + f"  finish = {act}(edges({edges}),{num(size)})\n}}\n"
    check(text)
    return text
