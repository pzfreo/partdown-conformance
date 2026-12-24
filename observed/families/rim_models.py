"""Sections for one-ended edge treatments, in the stock's local frame."""

import math

import rewrite as rules
from edges import roll, round_elbow, tangent_rim
from solids import dot, local, shifted
from translate import Gap
from families.models import arc, line, round_rectangle
from families.junctions import union


def cut(a, b):
    return dict(op="difference", a=a, b=b)


def strip(p, origin, x, length, section):
    f = p["frame"]
    axis = [x[0] * u + x[1] * v for u, v in zip(f["x"], f["y"])]
    frame = dict(
        origin=shifted(p, [*origin, 0])["frame"]["origin"],
        x=axis,
        y=f["z"],
        z=rules.cross(axis, f["z"]),
    )
    return dict(kind="extrude", frame=frame, profile=[section], height=length)


def selections(p, f, vs):
    selected = set()
    for point in f["points"]:
        x, y, z = local(p, point)
        if min(abs(z), abs(z - p["height"])) < 1e-8:
            hits = [
                (i, "top" if z > p["height"] / 2 else "base")
                for i, b in enumerate(vs)
                if abs(rules.orient(vs[i - 1], b, [x, y]))
                < 1e-8 * math.dist(vs[i - 1], b)
                and dot([x - b[0], y - b[1]], [x - vs[i - 1][0], y - vs[i - 1][1]]) < 0
            ]
        else:
            hits = [
                (i, "vertical")
                for i, v in enumerate(vs)
                if 0 < z < p["height"] and math.dist([x, y], v) < 1e-8
            ]
        if len(hits) != 1 or hits[0] in selected:
            raise Gap("need separate edge witnesses")
        selected.add(hits[0])
    return selected


def polygon(p, f, vs):
    r, h = f["size"], p["height"]
    selected = selections(p, f, vs)
    if selected == {(i, "top") for i in range(len(vs))}:
        # Intersect the rounded supporting half-spaces. Adjacent cylinders
        # meet in a miter and the upright edges stay sharp.
        result = p
        span = max(math.dist(a, b) for a in vs for b in vs)
        for i, b in enumerate(vs):
            a = vs[i - 1]
            length = math.dist(a, b)
            u, v = [(t - s) / length for s, t in zip(a, b)]
            if any(rules.orient(a, b, q) < 0 for q in vs):
                raise Gap("need a convex footprint")
            section = [
                line([-r, h], [0, h]),
                line([0, h], [0, h - r]),
                arc([-r, h - r], r, 0, math.pi / 2),
            ]
            result = cut(
                result,
                strip(
                    p, [b[0] + span * u, b[1] + span * v], [v, -u], 3 * span, section
                ),
            )
        return result
    if len(vs) != 6:
        raise Gap("need L prism")
    w, d = vs[1][0], vs[2][1]
    u, v = vs[3][0], vs[4][1]
    if not (
        0 < u < w
        and 0 < d < v
        and vs == [[0, 0], [w, 0], [w, d], [u, d], [u, v], [0, v]]
    ):
        raise Gap("need axis-aligned L")
    box = dict(kind="box", frame=p["frame"], size=[w, d, h])
    if selected != {(3, "top"), (4, "top"), (3, "vertical")}:
        return round_elbow(box, dict(box, size=[u, v, h]), f)
    if r >= min(u, d, w - u, v - d):
        raise Gap("corner reaches adjacent edge")
    # Remove a rounded notch. At the top the notch radius grows from
    # r to 2r along the inside quarter of a circle centred at (2r,h-r).
    x, y = u + r, d + r
    section = [
        line([0, 0], [r, 0]),
        line([r, 0], [r, h - r]),
        arc([2 * r, h - r], r, math.pi, math.pi / 2),
        line([2 * r, h], [0, h]),
        line([0, h], [0, 0]),
    ]
    result = dict(box, size=[w, v, h])
    result = cut(result, dict(shifted(box, [x, y, 0]), size=[w - x, v - y, h]))
    result = cut(result, strip(p, [w, y], [0, -1], w - x, section))
    result = cut(result, strip(p, [x, y], [-1, 0], v - y, section))
    return cut(
        result,
        dict(kind="revolve", frame=shifted(p, [x, y, 0])["frame"], profile=[section]),
    )


def pivot(p, f):
    """Trial only. The cap leaves a crease at the foot of each pivot."""

    xs, ys, rho = round_rectangle(p)
    h, r = p["height"], f["size"]
    t = r - rho
    if not 0 < t < min(xs[1] - xs[0], ys[1] - ys[0]) / 2:
        raise Gap("need four distinct pivots")
    # Check the tangent chain and witness using its own plan radius.
    tangent_rim(p, dict(f, size=rho))
    core = [
        [xs[i] + (1 - 2 * i) * t, ys[j] + (1 - 2 * j) * t]
        for i, j in [(0, 0), (1, 0), (1, 1), (0, 1)]
    ]
    section = [
        line([0, 0], [r, 0]),
        arc([0, 0], r, 0, math.pi / 2),
        line([0, r], [0, 0]),
    ]
    upper = roll(dict(shifted(p, [0, 0, h - r]), height=r), core, section)
    return union(dict(p, height=h - r), upper)


def arc_cut(p, a, r):
    R, h = a["radius"], p["height"]
    # Cut the outside of a quarter-circle meridian.
    section = [
        line([R - r, h], [R, h]),
        line([R, h], [R, h - r]),
        arc([R - r, h - r], r, 0, math.pi / 2),
    ]
    return dict(
        kind="revolve", frame=shifted(p, [*a["center"], 0])["frame"], profile=[section]
    )


def kink(p, f, loop):
    if [list(s) for s in loop] != [
        ["line"],
        ["arc"],
        ["arc"],
        ["line"],
        ["line"],
    ] or len(f["points"]) != 2:
        raise Gap("need adjoining circular sectors")
    a, b = [s["arc"] for s in loop[1:3]]
    r = f["size"]
    if not (
        a["radius"] > b["radius"] > r
        and 0 < b["start"] - a["start"] - a["sweep"] < math.pi / 2
    ):
        raise Gap("need convex change of tangent")
    # The split follows the second sector's starting radius. Round that
    # sector alone, restore the first and trim the common outside rim.
    joint = None
    for s, point in zip([a, b], f["points"]):
        x, y, z = local(p, point)
        cx, cy = s["center"]
        t = (math.atan2(y - cy, x - cx) - s["start"]) % math.tau
        if not (
            0 < t < s["sweep"] < math.pi
            and abs(math.hypot(x - cx, y - cy) - s["radius"]) < 1e-8
            and abs(z - p["height"]) < 1e-8
        ):
            raise Gap("need both upper arcs")
        angle = s["start"] + s["sweep"]
        if joint is None:
            joint = [
                cx + s["radius"] * math.cos(angle),
                cy + s["radius"] * math.sin(angle),
            ]

    def endpoint(s, angle):
        return [
            c + s["radius"] * t
            for c, t in zip(s["center"], (math.cos(angle), math.sin(angle)))
        ]

    if (
        loop[-1]["line"] != [b["center"], a["center"]]
        or loop[0]["line"][0] != a["center"]
        or loop[3]["line"][1] != b["center"]
        or math.dist(loop[0]["line"][1], endpoint(a, a["start"])) > 1e-10
        or math.dist(loop[3]["line"][0], endpoint(b, b["start"] + b["sweep"])) > 1e-10
        or math.dist(joint, endpoint(b, b["start"])) > 1e-10
    ):
        raise Gap("need radial end walls")
    small = dict(p, profile=[[loop[2], loop[3], line(b["center"], joint)]])
    rest = dict(p, profile=[[loop[0], loop[1], line(joint, b["center"]), loop[4]]])
    return cut(union(cut(small, arc_cut(p, b, r)), rest), arc_cut(p, a, r))


def convert(request):
    if request.get("op") in ("union", "intersection", "difference"):
        return dict(request, a=convert(request["a"]), b=convert(request["b"]))
    p = request.get("a") or {}
    if (
        request.get("op") not in ("fillet", "chamfer")
        or p.get("kind") != "extrude"
        or len(p["profile"]) != 1
    ):
        return request
    f = request["feature"]
    loop = p["profile"][0]
    try:
        if not 0 < f["size"] < p["height"]:
            raise Gap("reaches opposite cap")
        if f["act"] == "chamfer":
            return tangent_rim(p, f, bevel=True)
        if all("line" in s for s in loop):
            return polygon(p, f, [s["line"][0] for s in loop])
        if (
            len(f["points"]) == 1
            and abs(local(p, f["points"][0])[2] - p["height"]) < 1e-8
        ):
            return pivot(p, f)
        return kink(p, f, loop)
    except Gap:
        return request
