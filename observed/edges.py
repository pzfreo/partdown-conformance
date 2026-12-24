"""Reduce parallel edge histories and planar face offsets to local sketches."""

from decimal import Decimal as D
import math

import rewrite as rules
from profiles import lines, rounded
from rounds import sweep
from solids import local, shifted, dot
from translate import Gap, similarity


def joined_box(a, b):
    """Coalesce two parallel boxes sharing a complete face."""
    if b.get("op") == "transform" and b["a"].get("kind") == "box":
        b = similarity(b["a"], b["matrix"])[0]
    if a.get("kind") != "box" or b.get("kind") != "box":
        raise Gap("need two boxes")
    base = local(a, b["frame"]["origin"])
    size = a["size"].copy()
    low = [0.0, 0.0, 0.0]
    joined = []
    for i, k in enumerate("xyz"):
        direction = dot(a["frame"][k], b["frame"][k])
        sign = math.copysign(1, direction)
        if math.dist(a["frame"][k], [sign * x for x in b["frame"][k]]) > 1e-12:
            raise Gap("misaligned boxes")
        left, right = sorted([base[i], base[i] + sign * b["size"][i]])
        if abs(left) < 1e-10 and abs(right - size[i]) < 1e-10:
            continue
        if min(abs(right), abs(left - size[i])) > 1e-10:
            raise Gap("partial face join")
        joined.append(i)
        low[i] = min(0, left)
        size[i] = max(size[i], right) - low[i]
    if len(joined) != 1:
        raise Gap("need one common face")
    return dict(shifted(a, low), size=size)


def parallel_box(p, feature):
    """Take a section normal to the chosen box edges."""
    widths = p["size"]
    axes = set(range(3))
    for pt in feature["points"]:
        q = local(p, pt)
        if any(x < -1e-8 or x > w + 1e-8 for x, w in zip(q, widths)):
            raise Gap("outside box")
        inside = {i for i, x in enumerate(q) if 1e-8 < x < widths[i] - 1e-8}
        if len(inside) != 1:
            raise Gap("need a point on an edge")
        axes &= inside
    if len(axes) != 1:
        raise Gap("need parallel edges")
    k = axes.pop()
    order = [(k + i) % 3 for i in (1, 2, 0)]
    f = p["frame"]
    return dict(
        p,
        size=[widths[i] for i in order],
        frame=dict(
            origin=f["origin"], **{a: f["xyz"[i]] for a, i in zip("xyz", order)}
        ),
    )


def successive(p, first, second):
    """A bevel replaces a vertex with two selectable endpoints."""
    if len(p["profile"]) != 1 or not all("line" in s for s in p["profile"][0]):
        raise Gap("need one polygon")
    vertices = [s["line"][0] for s in p["profile"][0]]
    radii = [0] * len(vertices)
    for f in (first, second):
        r = f["size"]
        if not f["points"] or r <= 0:
            raise Gap("invalid finish")
        selected = set()
        for pt in f["points"]:
            x, y, z = local(p, pt)
            hits = [i for i, v in enumerate(vertices) if math.dist([x, y], v) < 1e-8]
            if (
                not 1e-8 < z < p["height"] - 1e-8
                or len(hits) != 1
                or hits[0] in selected
                or radii[hits[0]]
            ):
                raise Gap("need distinct upright edges")
            selected.add(hits[0])
        if f["act"] == "fillet":
            for i in selected:
                radii[i] = r
            continue
        result = []
        for i, v in enumerate(vertices):
            if i not in selected:
                result.append((v, radii[i]))
                continue
            for j in ((i - 1) % len(vertices), (i + 1) % len(vertices)):
                w = vertices[j]
                length = math.dist(v, w)
                if length <= r * (1 + (j in selected)):
                    raise Gap("meeting bevels")
                result.append(([a + (b - a) * r / length for a, b in zip(v, w)], 0))
        vertices, radii = zip(*result)
        radii = list(radii)
    # A radius r consumes r*cot(theta/2) of each adjacent straight.
    # An intersecting pair would need a new tangent to the earlier arc.
    setbacks = []
    for i, (v, r) in enumerate(zip(vertices, radii)):
        a, b = vertices[i - 1], vertices[(i + 1) % len(vertices)]
        u, w = ([x - y for x, y in zip(q, v)] for q in (a, b))
        cross = abs(u[0] * w[1] - u[1] * w[0])
        if not cross:
            raise Gap("degenerate turn")
        setbacks.append(r * (math.hypot(*u) * math.hypot(*w) + dot(u, w)) / cross)
    if any(
        setbacks[i - 1] + setbacks[i] >= math.dist(v, vertices[i - 1])
        for i, v in enumerate(vertices)
    ):
        raise Gap("meeting corner finishes")
    points = [tuple(D(str(x)) for x in v) for v in vertices]
    return sweep(
        p,
        rules.convex(points, [D(str(r)) for r in radii])
        if any(radii)
        else rules.outline(points),
    )


def inset(p, feature):
    """Clip a convex extrusion by all its inward-shifted planes."""
    t = -feature["values"][0]
    h = p["height"]
    if (
        not 0 < 2 * t < h
        or len(p["profile"]) != 1
        or not all("line" in s for s in p["profile"][0])
    ):
        raise Gap("need a convex prism and a positive inset")
    points = [s["line"][0] for s in p["profile"][0]]
    planes = []
    for a, b in zip(points, points[1:] + points[:1]):
        length = math.dist(a, b)
        if not length:
            raise Gap("zero length side")
        n = [(a[1] - b[1]) / length, (b[0] - a[0]) / length]
        offset = dot(a, n)
        if min(dot(q, n) - offset for q in points) < -1e-10:
            raise Gap("nonconvex profile")
        planes.append((n, offset))
    faces = set()
    for pt in feature["points"]:
        x, y, z = local(p, pt)
        distances = [dot([x, y], n) - c for n, c in planes] + [z, h - z]
        hits = [i for i, d in enumerate(distances) if abs(d) < 1e-8]
        if len(hits) != 1 or min(distances) < -1e-8:
            raise Gap("ambiguous face")
        faces.add(hits[0])
    if len(faces) != len(planes) + 2:
        raise Gap("need all faces selected")
    for n, c in planes:
        out = []
        for a, b in zip(points, points[1:] + points[:1]):
            u, v = dot(a, n) - c - t, dot(b, n) - c - t
            if u >= 0:
                out.append(a)
            if u * v < 0:
                out.append([x + (y - x) * u / (u - v) for x, y in zip(a, b)])
        if len(out) < 3:
            raise Gap("collapsed profile")
        points = out
    return dict(shifted(p, [0, 0, t]), height=h - 2 * t, profile=[lines(points)])


def tangent_rim(stock, feature, *, bevel=False):
    """Sweep one edge section around a convex, uniformly rounded polygon."""
    if len(feature["points"]) != 1 or feature["act"] != (
        "chamfer" if bevel else "fillet"
    ):
        raise Gap("need one tangent rim")
    d = feature["size"]
    if stock.get("op") == "fillet":
        p = stock["a"]
        first = stock["feature"]
        radius = first["size"]
        if p.get("kind") != "extrude" or len(p["profile"]) != 1:
            raise Gap("need rounded rectangle")
        loop = p["profile"][0]
        if not all("line" in s for s in loop) or len(first["points"]) != len(loop):
            raise Gap("need all polygon corners")
        corners = [s["line"][0] for s in loop]
        remaining = set(map(tuple, corners))
        for pt in first["points"]:
            x, y, z = local(p, pt)
            hits = [
                v
                for v in remaining
                if math.dist(v, [x, y]) < 1e-8 and 0 < z < p["height"]
            ]
            if len(hits) != 1:
                raise Gap("need all upright edges")
            remaining.remove(hits[0])
        # Intersect each adjacent pair of inward parallel lines.
        core = []
        for i, q in enumerate(corners):
            a, b = corners[i - 1], corners[(i + 1) % len(corners)]
            if rules.orient(a, q, b) <= 0:
                raise Gap("need convex corners")
            u, v = ([(x - y) / math.dist(t, q) for x, y in zip(t, q)] for t in (a, b))
            scale = radius / abs(u[0] * v[1] - u[1] * v[0])
            core.append([z + scale * (x + y) for z, x, y in zip(q, u, v)])
        for i, b in enumerate(core):
            if (
                dot(
                    [x - y for x, y in zip(b, core[i - 1])],
                    [x - y for x, y in zip(corners[i], corners[i - 1])],
                )
                <= 0
            ):
                raise Gap("meeting corners")
    else:
        p = stock
        if len(p["profile"]) != 1:
            raise Gap("need a single tangent loop")
        loop = p["profile"][0]
        if len(loop) < 6 or len(loop) % 2:
            raise Gap("need alternating arcs and lines")
        if "line" in loop[0]:
            loop = loop[1:] + loop[:1]
        if not all("arc" in a and "line" in b for a, b in zip(loop[::2], loop[1::2])):
            raise Gap("need alternating arcs and lines")
        arcs = [s["arc"] for s in loop[::2]]
        core = [a["center"] for a in arcs]
        radius = arcs[0]["radius"]
        for i, a in enumerate(arcs):
            if a["radius"] != radius or not 0 < a["sweep"] < math.pi:
                raise Gap("need equal convex arcs")
            for angle, q in (
                (a["start"], loop[2 * i - 1]["line"][1]),
                (a["start"] + a["sweep"], loop[2 * i + 1]["line"][0]),
            ):
                xy = [
                    v + radius * u
                    for v, u in zip(a["center"], (math.cos(angle), math.sin(angle)))
                ]
                if math.dist(q, xy) > 1e-10:
                    raise Gap("broken arc")
    x, y, z = local(p, feature["points"][0])
    h = p["height"]
    top = z > h / 2
    if min(abs(z), abs(z - h)) > 1e-8 or not (0 < d < h and d <= radius):
        raise Gap("rim exceeds the corner radius or reaches the opposite cap")
    # The section runs from the centre line to the outside wall. The same
    # section is swept along each straight and turned at each arc centre.

    if bevel:
        vertices = [[0, 0], [radius, 0], [radius, h - d], [radius - d, h]]
        if d < radius:
            vertices.append([0, h])
        if not top:
            vertices = [[x, h - y] for x, y in reversed(vertices)]
        section = lines(vertices)
    elif d == radius:
        # At equality the arc ends on the axis, so there is no flat
        # radial segment at this end of the turned section.
        arc = dict(
            arc=dict(
                center=[0, h - d if top else d],
                radius=d,
                start=0 if top else -math.pi / 2,
                sweep=math.pi / 2,
            )
        )
        if top:
            section = [
                dict(line=[[0, 0], [d, 0]]),
                dict(line=[[d, 0], [d, h - d]]),
                arc,
                dict(line=[[0, h], [0, 0]]),
            ]
        else:
            section = [
                arc,
                dict(line=[[d, d], [d, h]]),
                dict(line=[[d, h], [0, h]]),
                dict(line=[[0, h], [0, 0]]),
            ]
    else:
        section = rounded(
            [[0, 0], [radius, 0], [radius, h], [0, h]], {2 if top else 1: ("fillet", d)}
        )
    if all(rules.orient(core[i - 1], b, [x, y]) >= 0 for i, b in enumerate(core)):
        raise Gap("selection inside core")
    nearest = math.inf
    for i, b in enumerate(core):
        a = core[i - 1]
        length = math.dist(a, b)
        if not length or any(rules.orient(a, b, q) < -1e-10 for q in core):
            raise Gap("need convex centre polygon")
        u, v = [(t - s) / length for s, t in zip(a, b)]
        if stock.get("op") != "fillet":
            line = loop[2 * i - 1]["line"]
            for q, c in zip(line, [a, b]):
                if math.dist(q, [c[0] + v * radius, c[1] - u * radius]) > 1e-10:
                    raise Gap("non-tangent arc")
        t = max(0, min(length, (x - a[0]) * u + (y - a[1]) * v))
        nearest = min(nearest, math.dist([x, y], [a[0] + t * u, a[1] + t * v]))
    if abs(nearest - radius) > 1e-8:
        raise Gap("selection outside tangent rim")
    return roll(p, core, section)


def roll(p, core, section):
    """Sweep straight strips and disks around the vertices of a convex core."""
    result = dict(
        kind="extrude", frame=p["frame"], height=p["height"], profile=[lines(core)]
    )
    f = p["frame"]
    for i, b in enumerate(core):
        a = core[i - 1]
        length = math.dist(a, b)
        u, v = [(t - s) / length for s, t in zip(a, b)]
        origin = shifted(p, [*b, 0])["frame"]["origin"]
        outward = [v * j - u * k for j, k in zip(f["x"], f["y"])]
        reverse = [-u * j - v * k for j, k in zip(f["x"], f["y"])]
        frame = dict(origin=origin, x=outward, y=f["z"], z=reverse)
        strip = dict(kind="extrude", height=length, frame=frame, profile=[section])
        cap = dict(kind="revolve", frame=dict(f, origin=origin), profile=[section])
        for body in (strip, cap):
            result = dict(op="union", a=result, b=body)
    return result


def round_box(p, r):
    """Join a rectangular core to four rolled sides and four turned corners."""
    w, d, h = p["size"]
    if not 0 < 2 * r < min(w, d, h):
        raise Gap("meeting box rounds")
    core = [[r, r], [w - r, r], [w - r, d - r], [r, d - r]]
    section = [
        dict(arc=dict(center=[0, r], radius=r, start=-math.pi / 2, sweep=math.pi / 2)),
        dict(line=[[r, r], [r, h - r]]),
        dict(arc=dict(center=[0, h - r], radius=r, start=0, sweep=math.pi / 2)),
        dict(line=[[0, h], [0, 0]]),
    ]
    return roll(dict(p, height=h), core, section)


def round_elbow(a, b, feature):
    """Union of two rolled arms with their common concave seam left sharp."""
    if (
        a.get("kind") != "box"
        or b.get("kind") != "box"
        or a["frame"] != b["frame"]
        or feature["act"] != "fillet"
    ):
        raise Gap("need aligned arms")
    if a["size"][0] < b["size"][0]:
        a, b = b, a
    w, d, h = a["size"]
    u, v, z = b["size"]
    if not (w > u and v > d and h == z):
        raise Gap("need an L footprint")
    points = [[0, 0], [w, 0], [w, d], [u, d], [u, v], [0, v]]
    edges = [([*q, 0], [*q, h]) for i, q in enumerate(points) if i != 3]
    edges.extend(
        ([*points[i - 1], k], [*q, k]) for i, q in enumerate(points) for k in (0, h)
    )
    for pt in feature["points"]:
        q = local(a, pt)
        hits = [
            edge
            for edge in edges
            if all(
                abs(x - y) < 1e-8 if y == t else min(y, t) < x < max(y, t)
                for x, y, t in zip(q, *edge)
            )
        ]
        if len(hits) != 1:
            raise Gap("unresolved L edge")
        edges.remove(hits[0])
    if edges:
        raise Gap("need all convex edges")
    r = feature["size"]
    return dict(op="union", a=round_box(a, r), b=round_box(b, r))


def expand_prism(p, r):
    """An outward offset distributes over a union of rectangular arms."""
    if p.get("kind") == "box":
        expanded = dict(shifted(p, [-r] * 3), size=[w + 2 * r for w in p["size"]])
        return round_box(expanded, r)
    if p.get("kind") != "extrude" or len(p["profile"]) != 1:
        raise Gap("need a rectangular or L prism")
    boundary = p["profile"][0]
    if len(boundary) not in (4, 6) or not all("line" in s for s in boundary):
        raise Gap("need orthogonal sides")
    vertices = [s["line"][0] for s in boundary]
    if any(
        (a[0] == b[0]) == (a[1] == b[1])
        for a, b in zip(vertices, vertices[1:] + vertices[:1])
    ):
        raise Gap("need orthogonal sides")
    xs, ys = map(sorted, map(set, zip(*vertices)))
    if (
        len(xs) != len(ys)
        or 2 * len(xs) != len(vertices)
        or len(set(map(tuple, vertices))) != len(vertices)
    ):
        raise Gap("need a rectangular or L footprint")

    def arm(x0, x1, y0, y1):
        frame = shifted(p, [x0, y0, 0])["frame"]
        return expand_prism(
            dict(kind="box", frame=frame, size=[x1 - x0, y1 - y0, p["height"]]), r
        )

    if len(xs) == 2:
        return arm(*xs, *ys)
    missing = [(i, j) for i in (0, 2) for j in (0, 2) if [xs[i], ys[j]] not in vertices]
    if len(missing) != 1 or [xs[1], ys[1]] not in vertices:
        raise Gap("need one missing corner")
    i, j = missing[0]
    x0, x1 = sorted([xs[2 - i], xs[1]])
    y0, y1 = sorted([ys[2 - j], ys[1]])
    return dict(op="union", a=arm(xs[0], xs[2], y0, y1), b=arm(x0, x1, ys[0], ys[2]))
