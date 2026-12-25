"""Intersect a turned spline with its cap and construct exact convex rim contacts."""

from math import dist, hypot
from families import extended
from families.cubic import coefficients
from families.followup import require
from translate import vec
from worker import Program


def outline(p, height, feature):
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
        require(
            feature["act"] == "fillet" and feature["size"] > 0 and feature["points"]
        )
        for x, y, z in feature["points"]:
            (s,) = [k for k, q in rims.items() if dist((hypot(x, y), z), q) < 1e-10]
            require(s not in active)
            active.add(s)

    def contact(s):
        r = feature["size"] if s in active else 0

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
    require(4 < lo < 6 < 7 < hi < 9 and left[0] <= a[0] < b[0] <= right[0])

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
    commands.append(line(b))
    if n:
        commands.append(f"arc({vec(right)},through:{vec(n)})")
    commands.extend(map(line, [ray(right), (14, 9), (2, 9), ray(left)]))
    return lo, hi, "path(" + ",".join(commands) + ")"


def render(req):
    feature = req.get("feature")
    base = req["a"] if feature else req
    require(base.get("op") == "intersection")
    p = base["a"]
    require(p["kind"] == "revolve")
    h = extended.cap_height(base)
    lo, hi, path = outline(p, h, feature)
    stock = extended.body(p, lo, hi)
    text = (
        stock[:-2]
        + f"  sketch limit on xz(0) {{ boundary = {path} }}\n  finish = cut(limit,axis:y,at:0)\n}}\n"
    )
    return Program(text, stock.tool, *stock.additional.values())
