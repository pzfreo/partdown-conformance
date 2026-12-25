"""Circular rims of an ellipse clipped above its half-height or cut from a drum."""
from math import dist, hypot, sqrt, tau

from families.analytic_edges import check as check_finish
from families.followup import EPS, require
from families.contacts import append
from families.pivot import path
from rounds import sweep
from solids import local
from translate import num, place, vec


def cap(a, c, left=False):
    if a == c == 2:
        return path([0, 1], [sqrt(3), 1], [0, 2, 1, sqrt(3)])
    # The clipping rectangle has a corner at (0,c/2) and clears the upper pole.
    return (f"ellipse({2*a},{2*c},center:[0,0])", "&",
            f"rect({2*a},{c},center:[{-a if left else a},{c}])")


GROOVE = "rect(6,12,center:[3,6])"
TOOL = "ellipse(6,3,center:[6,6])"
AXES = ((3, 2), (2, 3), (2, 2))


def conic(segment, start, control, end, weight):
    q = segment["conic"]
    require(abs(q["w"] - weight) < EPS)
    for key, point in zip(("a", "apex", "b"), (start, control, end)):
        require(dist(q[key], point) < EPS)


def geometry(stock):
    require(stock["kind"] == "revolve" and stock["angle"] == tau)
    profile, = stock["profile"]
    if len(profile) == 3:
        base, curve, axis = profile
        for a, c in AXES:
            radius = sqrt(3)*a/2
            if dist(base["line"][1], (radius, c/2)) < EPS:
                require(base["line"][0] == [0, c/2])
                require(axis["line"] == [[0, c], [0, c/2]])
                conic(curve, (radius, c/2), (a/sqrt(3), c), (0, c), sqrt(3)/2)
                return cap(a, c), [(radius, c/2)]
        require(False)
    first, low, lower, upper, high, last, axis = profile
    require([e["line"] for e in (first, low, high, last, axis)] == [
        [[0, 0], [6, 0]], [[6, 0], [6, 4.5]], [[6, 7.5], [6, 12]],
        [[6, 12], [0, 12]], [[0, 12], [0, 0]]])
    conic(lower, (6, 4.5), (3, 4.5), (3, 6), sqrt(0.5))
    conic(upper, (3, 6), (3, 7.5), (6, 7.5), sqrt(0.5))
    return GROOVE, [(6, 4.5), (6, 7.5)]


def check(text, left=False):
    if "ellipse(" not in text:
        check_finish(text)
        return
    if TOOL in text:
        assert f"    r0_0 = {GROOVE}\n" in text
        block = f"    r1_0 = {TOOL}\n"
        assert block + "  }\n  body1 = cut(plan1,axis:y,at:0)" in text
        check_finish(text.replace(block, ""))
        return
    for first, op, second in (cap(a, c, left) for a, c in AXES if a != c):
        block = (f"    r0_0 = {first}\n    r0_1 = {second}\n"
                 f"    r0_2 = r0_0 {op} r0_1\n")
        if block in text:
            assert text.count("ellipse(") == 1
            check_finish(text.replace(block, ""))
            return
    raise AssertionError("unrecognised oval profile")


def render(req):
    op = req.get("op")
    require(op in (None, "fillet", "chamfer"))
    stock = req["a"] if op else req
    region, rims = geometry(stock)
    text = sweep(stock, region, True)
    if region == GROOVE:
        f = stock["frame"]
        plane = place(f["origin"], [-y for y in f["y"]], f["x"])
        text = append(text, plane, TOOL, "cut({plan},axis:y,at:0)")
    if op:
        f = req["feature"]
        require(f["act"] == op and f["size"] > 0)
        pt, = f["points"]
        x, y, z = local(stock, pt)
        require(any(dist((hypot(x, y), z), rim) < EPS for rim in rims))
        text = text[:-2] + f"  finish = {op}(edges(near: {vec(pt)}),{num(f['size'])})\n}}\n"
    check(text)
    return text
