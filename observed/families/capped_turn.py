"""Intersect a turned spline with its cap and construct exact rim contacts."""

from math import dist, hypot
from families import extended
from families.cubic import coefficients
from families.followup import require
from translate import vec
from worker import Program


def outline(p, height, feature, upper=False):
    sigma = -1 if upper else 1
    controls = p["profile"][0][0]["spline"]["ctrl"]

    def section(t):
        j = int(t)
        poly = list(zip(*coefficients(*controls[j : j + 4])))
        dx, dy = extended.drv(poly, t - j)
        x, y = extended.val(poly, t - j)
        return (x, y), (-dy / hypot(dx, dy), dx / hypot(dx, dy))

    def root(test, sign):
        lo, hi = (4, 6) if sign < 0 else (7, 9)
        require(sign * test(lo) < 0 < sign * test(hi))
        for _ in range(54):
            m = (lo + hi) / 2
            if sign * test(m) > 0:
                hi = m
            else:
                lo = m
        require(abs(test(m)) < 1e-12)
        return m

    def edge(sign):
        t = root(lambda t: section(t)[0][1] - height, sign)
        return section(t)[0]

    rims = {s: edge(s) for s in (-1, 1)}
    active = set()
    if feature:
        act = feature["act"]
        require(act in ("fillet", "chamfer", "chamfer_two") and feature["size"] > 0)
        points = feature["points"]
        planar = curved = feature["size"]
        if act == "chamfer_two":
            rim, witness = points
            points = [rim]
            (curved,) = feature["radii"]
            require(curved > 0)
            if abs(witness[2] - height) > 1e-10:
                # The named witness is on the spline wall.
                require((witness[2] - height) * sigma < 0)
                planar, curved = curved, planar
        require(points)
        for x, y, z in points:
            (s,) = [k for k, q in rims.items() if dist((hypot(x, y), z), q) < 1e-10]
            require(s not in active)
            active.add(s)

    def contact(s):
        # The wall distance is the chord from the original edge.
        if s in active and act != "fillet":
            edge = rims[s]
            start = root(lambda t: section(t)[0][1] - height, s)
            end = start - s * sigma

            def gap(t):
                return dist(section(t)[0], edge) - curved

            require(gap(start) < 0 < gap(end))
            for _ in range(55):
                t = (start + end) / 2
                if gap(t) < 0:
                    start = t
                else:
                    end = t
            require(abs(gap(t)) < 1e-12)
            a = section(t)[0]
            return t, a, (edge[0] - s * sigma * planar, height), None
        r = sigma * feature["size"] if s in active else 0

        def center(t):
            a, n = section(t)
            return extended.linear((1, a), (r, n))

        t = root(lambda t: center(t)[1] + r - height, s)
        a, n = section(t)
        c = center(t)
        top = (c[0], height)
        if not r:
            return t, a, top, None
        require(0 < n[1] < 1 and n[0] * s < 0)
        mid = extended.linear((1, c), (1, extended.far((-n[0], 1 - n[1]), r)))
        return t, a, top, mid

    lo, left, a, m = contact(-1)
    hi, right, b, n = contact(1)
    require(4 < lo < 6 < 7 < hi < 9 and a[0] < b[0])

    def ray(q):
        # Extend the endpoint along the final cutter edge beyond the blank.
        x, y = q
        require(abs(x - 8) > 2 and 2 < y < 5)
        return (2 if x < 8 else 14, 5 + 6 * (y - 5) / abs(x - 8))

    def line(q):
        return f"line({vec(q)})"

    commands = [vec(left)]
    if m:
        commands.append(f"arc({vec(a)},through:{vec(m)})")
    elif -1 in active:
        commands.append(line(a))
    commands.append(line(b))
    if n:
        commands.append(f"arc({vec(right)},through:{vec(n)})")
    elif 1 in active:
        commands.append(line(right))
    outside = 0 if upper else 9
    commands.extend(map(line, [ray(right), (14, outside), (2, outside), ray(left)]))
    return lo, hi, "path(" + ",".join(commands) + ")"


def render(req):
    if req.get("kind") in ("revolve", "box"):
        return extended.render(req)
    feature = req.get("feature")
    if req.get("op") == "direct":
        require(req["action"] == "chamfer_two")
        d, e = req["values"]
        feature = dict(act=req["action"], size=d, radii=[e], points=req["points"])
    base = req["a"] if feature else req
    plate = base.get("op") == "union"
    if plate:
        foot = base["b"]
        base = base["a"]
    require(base.get("op") == "intersection")
    p = base["a"]
    require(p["kind"] == "revolve")
    box = base["b"]
    h = box["frame"]["origin"][2]
    upper = box["frame"]["x"] == [0, 0, 1]
    if upper:
        require(
            box
            == dict(
                kind="box",
                size=[10000] * 3,
                frame=dict(
                    origin=[-5000, -5000, h], x=[0, 0, 1], y=[1, 0, 0], z=[0, 1, 0]
                ),
            )
        )
    else:
        extended.cap_height(base)
    if plate:
        require(
            upper
            and foot
            == dict(
                kind="box",
                size=[32, 32, 3],
                frame=dict(extended.WORLD, origin=[-16, -16, h - 3]),
            )
        )
    lo, hi, path = outline(p, h, feature, upper)
    stock = extended.body(p, lo, hi, upper)
    text = (
        stock[:-2]
        + f"  sketch limit on xz(0) {{ boundary = {path} }}\n  finish = cut(limit,axis:y,at:0)\n"
    )
    if plate:
        text += f"  sketch base on xy({h-3}) {{ slab = rect(32,32) }}\n  plate = extrude(base,3)\n"
    return Program(text + "}\n", stock.tool, *stock.additional.values())
