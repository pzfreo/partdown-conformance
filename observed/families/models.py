"""Pilot reductions. Input is a modelling request, never a test ID or verdict."""

import math

import rewrite as rules
from edges import roll, expand_prism
from profiles import holes, rounded
from solids import shifted, local, dot
from translate import Gap


def line(a, b):
    return dict(line=[a, b])


def arc(c, r, a, b):
    return dict(arc=dict(center=c, radius=r, start=a, sweep=b - a))


def expanded_cone(p, t):
    """Offset the meridian and connect the side normal to each cap normal."""
    a, b, h = p["bottom"], p["top"], p["height"]
    theta = math.atan2(a - b, h)
    dr, dz = t * math.cos(theta), t * math.sin(theta)
    loop = []
    if a:
        loop.append(line([0, -t], [a, -t]))
    loop.extend(
        [
            arc([a, 0], t, -math.pi / 2, theta),
            line([a + dr, dz], [b + dr, h + dz]),
            arc([b, h], t, theta, math.pi / 2),
        ]
    )
    if b:
        loop.append(line([b, h + t], [0, h + t]))
    loop.append(line([0, h + t], [0, -t]))
    return dict(kind="revolve", frame=p["frame"], profile=[loop])


def drilled(p, t):
    """Offset a rectangular plate with a single circular through hole."""
    if p.get("op") == "difference":
        plate, tool = p["a"], p["b"]
        if plate.get("kind") != "box" or tool.get("kind") != "cylinder":
            raise Gap("need one cylinder through a box")
        x, y, z = local(plate, tool["frame"]["origin"])
        w, d, h = plate["size"]
        if tool["frame"]["z"] != plate["frame"]["z"] or z > 0 or z + tool["height"] < h:
            raise Gap("need a normal through bore")
        r = tool["radius"]
        limits = (0, w, 0, d)
    else:
        loop = p["profile"][0]
        if len(loop) != 4 or not all("line" in s for s in loop):
            raise Gap("need rectangular plate")
        vs = [s["line"][0] for s in loop]
        xs, ys = map(sorted, map(set, zip(*vs)))
        if (
            len(xs) != 2
            or len(ys) != 2
            or any(a[0] != b[0] and a[1] != b[1] for a, b in zip(vs, vs[1:] + vs[:1]))
        ):
            raise Gap("need axis-aligned rectangle")
        limits = (*xs, *ys)
        (x, y), r = next(holes(p))
        plate = dict(p, profile=[loop])
        h = p["height"]
    if min(x - limits[0], limits[1] - x, y - limits[2], limits[3] - y) <= r:
        raise Gap("bore crosses wall")
    result = expand_prism(plate, t)
    frame = shifted(plate, [x, y, 0])["frame"]
    # When the offset closes the bore, keep the two shallow depressions.
    theta = math.acos(-min(1, r / t))
    dz = math.sqrt(max(0, t * t - r * r))
    lower = [line([0, -t], [r, -t]), arc([r, 0], t, -math.pi / 2, -theta)]
    upper = [arc([r, h], t, theta, math.pi / 2), line([r, h + t], [0, h + t])]
    if r > t:
        loops = [
            lower + [line([r - t, 0], [r - t, h])] + upper + [line([0, h + t], [0, -t])]
        ]
    else:
        loops = [
            lower + [line([0, -dz], [0, -t])],
            upper + [line([0, h + t], [0, h + dz])],
        ]
    for loop in loops:
        tool = dict(kind="revolve", frame=frame, profile=[loop])
        result = dict(op="difference", a=result, b=tool)
    return result


def round_rectangle(p):
    """Validate the four arcs and tangent lines and return their centre bounds."""
    loop = p["profile"][0]
    if len(p["profile"]) != 1 or len(loop) != 8:
        raise Gap("need one rounded rectangle")
    if "line" in loop[0]:
        loop = loop[1:] + loop[:1]
    if not all("arc" in a and "line" in b for a, b in zip(loop[::2], loop[1::2])):
        raise Gap("need tangent corners")
    r = loop[0]["arc"]["radius"]
    centers = [a["arc"]["center"] for a in loop[::2]]
    # Compare the centres against opposite corners. The arc endpoints
    # are computed trigonometrically and can differ by a few ulps.
    xs, ys = zip(centers[0], centers[2])
    if xs[0] >= xs[1] or ys[0] >= ys[1]:
        raise Gap("need a rectangular centre polygon")
    for i, center in enumerate(centers):
        target = [xs[i in (1, 2)], ys[i in (2, 3)]]
        if math.dist(center, target) > 8 * math.ulp(max(map(abs, (*xs, *ys, r)))):
            raise Gap("need a rectangular centre polygon")
        a = loop[2 * i]["arc"]
        if a["radius"] != r or abs(a["sweep"] - math.pi / 2) > 1e-12:
            raise Gap("need four equal quarter arcs")
        for j in (0, 1):
            angle = math.pi + (i + j) * math.pi / 2
            if (
                math.dist(
                    [math.cos(angle), math.sin(angle)],
                    [
                        math.cos(a["start"] + j * a["sweep"]),
                        math.sin(a["start"] + j * a["sweep"]),
                    ],
                )
                > 1e-10
            ):
                raise Gap("unexpected corner orientation")
            q = [v + r * u for v, u in zip(center, [math.cos(angle), math.sin(angle)])]
            if math.dist(q, loop[2 * i + 2 * j - 1]["line"][1 - j]) > 1e-10:
                raise Gap("broken tangent")
    return xs, ys, r


def hollow_round(p, feature):
    """Inset a rounded rectangle, allowing the corner arc to disappear."""
    if len(feature["points"]) != 1:
        raise Gap("need one opening")
    xs, ys, r = round_rectangle(p)
    x, y, z = local(p, feature["points"][0])
    h, t = p["height"], feature["size"]
    if (
        not 0 < t < h
        or min(abs(z), abs(z - h)) > 1e-8
        or not (xs[0] < x < xs[1] and ys[0] < y < ys[1])
    ):
        raise Gap("need a cap opening")
    lo, hi = xs[0] - r + t, xs[1] + r - t
    bottom, top = ys[0] - r + t, ys[1] + r - t
    if lo >= hi or bottom >= top:
        raise Gap("collapsed cavity")
    corners = {i: ("fillet", r - t) for i in range(4)} if r > t else {}
    inner = rounded([[lo, bottom], [hi, bottom], [hi, top], [lo, top]], corners)
    cavity = dict(
        shifted(p, [0, 0, t if z > h / 2 else 0]), height=h - t, profile=[inner]
    )
    return dict(op="difference", a=p, b=cavity)


def inset_edges(p, f, vs, h, r):
    """Check all prism edge witnesses and intersect adjacent inset lines."""
    if len(f["points"]) != 3 * len(vs):
        raise Gap("need every edge")
    selected = set()
    for point in f["points"]:
        x, y, z = local(p, point)
        if min(abs(z), abs(z - h)) < 1e-8:
            hits = [
                (i, z > h / 2)
                for i, b in enumerate(vs)
                if abs(rules.orient(vs[i - 1], b, [x, y]))
                < 1e-8 * math.dist(vs[i - 1], b)
                and dot([x - b[0], y - b[1]], [x - vs[i - 1][0], y - vs[i - 1][1]]) < 0
            ]
        else:
            hits = [
                (i, None)
                for i, v in enumerate(vs)
                if 0 < z < h and math.dist([x, y], v) < 1e-8
            ]
        if len(hits) != 1 or hits[0] in selected:
            raise Gap("need distinct edges")
        selected.add(hits[0])
    core = []
    for i, q in enumerate(vs):
        a, b = vs[i - 1], vs[(i + 1) % len(vs)]
        if rules.orient(a, q, b) <= 0:
            raise Gap("need a convex section")
        u, v = ([(x - y) / math.dist(t, q) for x, y in zip(t, q)] for t in (a, b))
        scale = r / abs(u[0] * v[1] - u[1] * v[0])
        core.append([z + scale * (x + y) for z, x, y in zip(q, u, v)])
    return core


def all_edges(p, f):
    """Roll a common radius along all edges of a convex prism."""
    if p["kind"] == "box":
        w, d, h = p["size"]
        vs = [[0, 0], [w, 0], [w, d], [0, d]]
    else:
        if len(p["profile"]) != 1 or not all("line" in s for s in p["profile"][0]):
            raise Gap("need one straight polygon")
        vs = [s["line"][0] for s in p["profile"][0]]
        h = p["height"]
    r = f["size"]
    if len(f["points"]) != 3 * len(vs) or not 0 < 2 * r < h:
        raise Gap("need all edges and separate rims")
    core = inset_edges(p, f, vs, h, r)
    for i, b in enumerate(core):
        if (
            dot(
                [x - y for x, y in zip(b, core[i - 1])],
                [x - y for x, y in zip(vs[i], vs[i - 1])],
            )
            <= 0
        ):
            raise Gap("meeting corners")
    section = [
        arc([0, r], r, -math.pi / 2, 0),
        line([r, r], [r, h - r]),
        arc([0, h - r], r, 0, math.pi / 2),
        line([0, h], [0, 0]),
    ]
    return roll(dict(p, height=h), core, section)


def reduce_request(request):
    p = request.get("a") or {}
    op = request.get("op")
    try:
        if (
            op == "direct"
            and request["action"] == "offset"
            and request["values"][0] > 0
        ):
            t = request["values"][0]
            if p.get("kind") == "cone":
                return expanded_cone(p, t)
            if p.get("op") == "difference" or (
                p.get("kind") == "extrude" and len(p["profile"]) == 2
            ):
                return drilled(p, t)
        if op == "shell" and p.get("kind") == "extrude":
            return hollow_round(p, request["feature"])
        if op == "fillet" and p.get("kind") in ("box", "extrude"):
            return all_edges(p, request["feature"])
    except Gap:
        pass
    return request
