"""Exact local sections for selected edges on previously joined or cut solids."""

import math

import rewrite as rules
from edges import roll
from profiles import rounded
from solids import local, shifted, dot
from translate import Gap
from families.models import arc, line, reduce_request, round_rectangle


def union(a, b):
    return dict(op="union", a=a, b=b)


def box_root(stock, f):
    """Add the material between a quarter circle and a sharp floor edge."""
    base, tool = stock["a"], stock["b"]
    if any(base["frame"][k] != tool["frame"][k] for k in "xyz"):
        raise Gap("need parallel boxes")
    pocket = stock["op"] == "difference"
    lo = local(base, tool["frame"]["origin"])
    span = tool["size"]
    hi = [v + w for v, w in zip(lo, span)]
    h = base["size"][2]
    r = f["size"]
    if not (
        0 < r < span[2] and all(0 < lo[i] < hi[i] < base["size"][i] for i in (0, 1))
    ):
        raise Gap("need an interior rectangular footprint")
    if pocket:
        if not (0 < lo[2] < h - r and hi[2] >= h and 2 * r < min(span[:2])):
            raise Gap("need an open pocket with separate rounds")
    elif abs(lo[2] - h) > 1e-8:
        raise Gap("need a boss on a flat cap")
    if not f["points"]:
        raise Gap("missing edge")
    picked = set()
    result = stock
    for point in f["points"]:
        q = local(tool, point)
        hits = [
            (i, end)
            for i in (0, 1)
            for end in (0, 1)
            if abs(q[i] - end * span[i]) < 1e-8 and 0 < q[1 - i] < span[1 - i]
        ]
        if abs(q[2]) > 1e-8 or len(hits) != 1 or hits[0] in picked:
            raise Gap("need separate floor edges")
        i, end = hits[0]
        picked.add((i, end))
        if not pocket and r > (base["size"][i] - hi[i] if end else lo[i]) + 1e-10:
            raise Gap("root extends beyond base")
        sign = (1 - 2 * end) * (1 if pocket else -1)
        fr = tool["frame"]
        x = [sign * s for s in fr["xy"[i]]]
        y = fr["z"]
        z = rules.cross(x, y)
        start = [0, 0, 0]
        start[i] = span[i] * end
        if dot(z, fr["yx"[i]]) < 0:
            start[1 - i] = span[1 - i]
        origin = shifted(tool, start)["frame"]["origin"]
        section = [
            line([0, 0], [r, 0]),
            arc([r, r], r, -math.pi / 2, -math.pi),
            line([0, r], [0, 0]),
        ]
        result = union(
            result,
            dict(
                kind="extrude",
                frame=dict(origin=origin, x=x, y=y, z=z),
                profile=[section],
                height=span[1 - i],
            ),
        )
    if not pocket and len(picked) > 1:
        raise Gap("need one straight boss edge")
    return result


def ledge(stock, features):
    """Roll a stepped radial section around a rounded rectangular pillar."""
    lower, upper = stock["a"], stock["b"]
    w, d, h = lower["size"]
    a = features[0]["size"]
    if not 0 < 2 * a < min(w, d) or len(features[0]["points"]) != 4:
        raise Gap("need four upright rounds")
    corners = {(x, y) for x in (0, w) for y in (0, d)}
    for pt in features[0]["points"]:
        x, y, z = local(lower, pt)
        hits = [q for q in corners if math.dist([x, y], q) < 1e-8 and 0 < z < h]
        if len(hits) != 1:
            raise Gap("need four distinct corners")
        corners.remove(hits[0])
    if (
        any(lower["frame"][k] != upper["frame"][k] for k in "xyz")
        or math.dist(local(lower, upper["frame"]["origin"]), [0, 0, h]) > 1e-8
    ):
        raise Gap("need a parallel cap")
    core = [[a, a], [w - a, a], [w - a, d - a], [a, d - a]]
    # Check the line and quarter arc geometry of the upper footprint.
    H = upper["height"]
    xs, ys, b = round_rectangle(upper)
    if math.dist([*xs, *ys], [a, w - a, a, d - a]) > 1e-9:
        raise Gap("corner centres must coincide")
    if b <= a:
        raise Gap("need an overhang")
    outer = inner = 0
    for feature in features[1:]:
        if len(feature["points"]) != 1:
            raise Gap("need one rim")
        x, y, z = local(upper, feature["points"][0])
        radial = math.hypot(max(a - x, x - w + a, 0), max(a - y, y - d + a, 0))
        if abs(z) > 1e-8 or feature["size"] <= 0:
            raise Gap("need lower rim")
        if abs(radial - b) < 1e-8 and not outer and not inner:
            outer = feature["size"]
        elif abs(radial - a) < 1e-8 and outer and not inner:
            inner = feature["size"]
        else:
            raise Gap("unresolved ledge rim")
    if outer >= min(H, b - a) or inner >= h:
        raise Gap("round exceeds ledge")
    vertices = [[0, -h], [a, -h], [a, 0], [b, 0], [b, H], [0, H]]
    if inner + outer < b - a:
        section = rounded(vertices, {3: ("fillet", outer)} if outer else {})
        if inner:
            section = rounded(vertices, {2: ("fillet", inner), 3: ("fillet", outer)})
    else:
        # The second arc is tangent to the first arc, not to the old flat.
        dx = b - outer - a - inner
        dz = math.sqrt((inner + outer) ** 2 - dx**2)
        z = outer - dz
        if not -h < z < 0:
            raise Gap("no tangent on the upright wall")
        angle = math.atan2(dz, dx)
        section = [
            line([0, -h], [a, -h]),
            line([a, -h], [a, z]),
            arc([a + inner, z], inner, math.pi, angle),
            arc([b - outer, outer], outer, angle - math.pi, 0),
            line([b, outer], [b, H]),
            line([b, H], [0, H]),
            line([0, H], [0, -h]),
        ]
    for segment in section:
        if "line" in segment:
            segment["line"] = [[x, z + h] for x, z in segment["line"]]
        else:
            segment["arc"]["center"][1] += h
    return roll(dict(upper, height=H + h, frame=lower["frame"]), core, section)


def ball_post(ball, post, f):
    """A plane through a ball centre meets the sphere along a great circle."""
    R = ball["radius"]
    r = f["size"]
    fr = post["frame"]
    origin = ball["frame"]["origin"]
    x, y, z = local(post, origin)
    _, d, h = post["size"]
    if (
        abs(x) > 1e-9
        or not 0 < y < d
        or not -R < z < 0
        or len(f["points"]) != 1
        or not 0 < r < R
    ):
        raise Gap("need one great-circle edge")
    px, py, pz = local(post, f["points"][0])
    if (
        abs(px) > 1e-8
        or not 0 < py < d
        or pz <= 0
        or abs(math.hypot(py - y, pz - z) - R) > 1e-8
    ):
        raise Gap("selection outside ball seam")
    # In a meridian, offset the post wall by r and the sphere by r.
    # The tangent on the ball divides the centre vector in ratio R/(R+r).
    c = math.sqrt(R * (R + 2 * r))
    u = -r * R / (R + r)
    v = c * R / (R + r)
    if h - z <= c or math.hypot(max(y, d - y), z) >= v:
        raise Gap("foot reaches another face")
    section = [
        line([0, u], [v, u]),
        arc([c, -r], r, math.atan2(u + r, v - c), math.pi / 2),
        line([c, 0], [0, 0]),
        line([0, 0], [0, u]),
    ]
    frame = dict(origin=origin, x=fr["z"], y=[-t for t in fr["y"]], z=fr["x"])
    disk = dict(kind="revolve", frame=frame, profile=[section])
    clip = dict(shifted(post, [-2 * r, 0, 0]), size=[3 * r, d, h])
    return union(union(dict(op="intersection", a=disk, b=clip), ball), post)


def convert(request):
    features = []
    stock = request
    while stock.get("op") == "fillet":
        features.insert(0, stock["feature"])
        stock = stock["a"]
    if len(features) == 1 and stock.get("op") == "intersection":
        from families.polyhedron import rounded_intersection

        return rounded_intersection(stock, features[0])
    if features and stock.get("op") in ("union", "difference"):
        kinds = (stock["a"].get("kind"), stock["b"].get("kind"))
        if stock["op"] == "union" and kinds == ("sphere", "box") and len(features) == 1:
            return ball_post(stock["a"], stock["b"], features[0])
        if kinds == ("box", "box") and len(features) == 1:
            return box_root(stock, features[0])
        if stock["op"] == "union" and kinds == ("box", "extrude"):
            return ledge(stock, features)
    return reduce_request(request)
