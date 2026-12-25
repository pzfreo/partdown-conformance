"""Equal treatment on two profile faces or one profile and a trimmed plane."""
from families.analytic_edges import check
from families.extensions import selected
from families.followup import EPS, require
from solids import local
from translate import num, vec
from worker import source


def planes(shape, point):
    if shape.get("op") == "intersection":
        return planes(shape["a"], point) + planes(shape["b"], point)
    require(shape["kind"] == "box")
    coords = local(shape, point)
    gaps = [min(x, size - x) for x, size in zip(coords, shape["size"])]
    require(min(gaps) >= -EPS)
    return sum(gap <= EPS for gap in gaps)


def render(req):
    op = req.get("op")
    if op not in ("fillet", "chamfer"):
        return source(req)
    stock, f = req["a"], req["feature"]
    require(f["act"] == op and f["size"] > 0)
    point, = f["points"]
    require(stock["op"] in ("union", "difference"))
    for body in (stock["a"], stock["b"]):
        if body.get("op") == "intersection":
            require(planes(body, point) == 1)
        else:
            selected(body, [point])
    edge = "edges(near: " + vec(point) + ")"
    text = source(stock)[:-2] + f"  finish = {op}({edge},{num(f['size'])})\n}}\n"
    check(text)
    return text
