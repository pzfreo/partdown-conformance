"""Represent a cubic as the middle interval of a longer chord-length spline."""

from math import hypot, cos, sin, sqrt, pi, dist, tau
from families.followup import require
from families.imported import filename
from families.cubic import coefficients
from translate import vec, num
from worker import Program, source


def linear(*pairs):
    return tuple(sum(c * p[i] for c, p in pairs) for i in range(2))


def rot(u, c, s):
    x, y = u
    return x * c - y * s, x * s + y * c


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sides(d, e, v, h, H):
    """Choose the outer direction, then solve the remaining two by circle intersection."""
    # Eliminating the first three derivatives leaves a vector equation.
    # See diagnostics/extended for its coefficients.
    A = 8 + 7 * H
    alpha = H * (1.5 - 1 / (2 + H))
    beta = H * (8.5 - 1 / (2 + H) - 2 / ((2 + H) * (1 + H)))
    gamma = 3 * A - 12 - 2 * H / ((2 + H) * (1 + H))
    w = linear((2 * A * (1 + h) - 4, d), (A * h, e), (-3 * A * h, v))
    for i in range(-30, 31):
        t = pi * i / 40
        u0 = rot(v, cos(t), sin(t))
        a = linear((1, w), (-alpha, u0))
        m = hypot(*a)
        c = (m * m + gamma * gamma - beta * beta) / (2 * m * gamma)
        if abs(c) > 1:
            continue
        for sign in (1, -1):
            u2 = rot(a, c / m, sign * sqrt(1 - c * c) / m)
            u1 = linear((gamma / beta, u2), (-1 / beta, a))
            yield [(h, u2), (h / H, u1), (h / H, u0)]


def val(poly, t):
    return [a + t * (b + t * (c + t * d)) for a, b, c, d in poly]


def drv(poly, t):
    return [b + t * (2 * c + 3 * d * t) for a, b, c, d in poly]


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def monotone(pts):
    return min(cross(a, b) / hypot(*a) / dist(a, b) for a, b in zip(pts, pts[1:]))


def wedge(poly, t, u, h, H):
    """Extend each end while keeping all derivative control edges in angular order."""
    a, b = val(poly, t), val(poly, u)
    r = dist(a, b)
    d = [x * (u - t) / r for x in drv(poly, t)]
    e = [x * (u - t) / r for x in drv(poly, u)]
    v = [(y - x) / r for x, y in zip(a, b)]
    score = monotone([a, linear((1, a), (r / 3, d)), linear((1, b), (-r / 3, e)), b])
    if score <= 0:
        return None

    def side(start, j, k, sign):
        best = 0
        for steps in sides(j, k, v, h, H):
            # Work from the central interval out to the clamped spline end.
            z, y, x = [p for _, p in steps]
            d2 = linear((3, z), (3 * h, v), (-2 * (1 + h), j), (-h, k))
            d1 = linear((3, y), (3 / H, z), (-2 * (1 + 1 / H), d2), (-1 / H, j))
            d0 = linear(
                (1.5 + 1 / (H + 2), x),
                (-0.5 - 1 / (H + 2) - 2 / ((H + 2) * (H + 1)), y),
                (2 / ((H + 2) * (H + 1)), z),
            )
            pts = [start]
            hull = [start]
            for (amount, direction), m, n in zip(steps, [j, d2, d1], [d2, d1, d0]):
                step = r * amount * sign
                q = linear((1, pts[-1]), (step, direction))
                hull.extend(
                    (
                        linear((1, pts[-1]), (step / 3, m)),
                        linear((1, q), (-step / 3, n)),
                        q,
                    )
                )
                pts.append(q)
            value = monotone(hull if sign == 1 else hull[::-1])
            if value > best:
                best = value
                result = pts
        return result if best > 0 else None

    s = side(a, d, e, -1)
    if not s:
        return None
    f = side(b, e, d, 1)
    if not f:
        return None
    return s[::-1] + f


def split(poly, t=0, u=1):
    """Bisect when the chord geometry or the sector angle prevents an extension."""
    require(u - t >= 0.005, "unable to extend cubic")
    for H in (6, 2, 20):
        q = wedge(poly, t, u, 0.04, H)
        if q and dot(q[0], q[-1]) > 0.5 * hypot(*q[0]) * hypot(*q[-1]):
            return [q]
    m = (t + u) / 2
    return split(poly, t, m) + split(poly, m, u)


def far(q, r):
    return linear((r / hypot(*q), q))


def tool(q, turn):
    """Cut off the three auxiliary intervals at each end with two radial planes."""

    def pos(a, s):
        return vec(linear((1, (8, 5)), (2 / 7, a)) if turn else linear((s, a)))

    def path(s):
        points = [pos(a, s) for a in q]
        radius = 22 if turn else 40
        return (
            "path("
            + points[0]
            + ",spline(["
            + ",".join(points[1:])
            + "]),line("
            + pos(far(q[-1], radius), s)
            + "),line("
            + pos(far(q[0], radius), s)
            + "))"
        )

    lines = ["partdown 2", 'part "Cubic sector" {']
    if turn:
        lines += [
            "  sketch section on xz(0) { rim = " + path(1) + " }",
            "  rough = revolve(section,axis:y,at:0)",
        ]
    else:
        lines += [
            "  sketch bottom on xy(-1) { rim = " + path(1.04) + " }",
            "  sketch top on xy(11) { cap = " + path(0.56) + " }",
            "  rough = loft([bottom,top])",
        ]
    for i, (p, e, sign) in enumerate([(q[3], q[0], -1), (q[4], q[-1], 1)]):
        r = 26 if turn else 55
        tri = [(0, 0), far(p, r), rot(far(e, r), cos(0.12), sign * sin(0.12))]
        plane = "xz(0)" if turn else "xy(12)"
        call = "axis:y,at:0" if turn else "depth:14"
        lines += [
            f"  sketch clip{i} on {plane} {{ shape{i} = polygon(["
            + ",".join(pos(a, 1) for a in tri)
            + "]) }",
            f"  end{i} = cut(clip{i},{call})",
        ]
    return "\n".join([*lines, "}", ""])


WORLD = dict(origin=[0, 0, 0], x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1])


def body(p, lo=0, hi=10, upper=False):
    turn = p["kind"] == "revolve"
    require(p["frame"] == WORLD and p["kind"] in ("revolve", "loft"))
    ((edge,),) = p["profile"]
    curve = edge["spline"]
    ctrl = curve["ctrl"]
    require(
        curve["degree"] == 3
        and len(ctrl) == 13
        and ctrl[:3] == ctrl[-3:]
        and curve["knots"] == list(range(17))
    )
    lines = ["partdown 2", 'part "Periodic body" {']
    if turn:
        require(p["angle"] == tau)
        ctrl = [((x - 8) * 3.5, (y - 5) * 3.5) for x, y in ctrl]
        lines += [
            "  sketch blank on xz(0) { ring = rect(8,6,center:[8,4.5]) }",
            "  stock = revolve(blank,axis:y,at:0)",
        ]
    else:
        require(p["height"] == 10 and p["scale"] == 0.6)
        ((top,),) = p["top"]
        require(
            top["spline"] == dict(curve, ctrl=[[0.6 * x, 0.6 * y] for x, y in ctrl])
        )
        lines += [
            "  sketch blank on xy(0) { slab = rect(28,19,center:[0,-2.5]) }",
            "  stock = extrude(blank,10)",
        ]
    require(all(abs(x) <= 14 and -12 < y < 7 for x, y in ctrl))
    tools = []
    for j in range(10):
        poly = list(zip(*coefficients(*ctrl[j : j + 4])))
        start, end = (0, lo) if upper and j < lo else (hi, 10) if upper else (lo, hi)
        if j + 1 <= start or j >= end:
            continue
        for q in split(poly, max(start - j, 0), min(end - j, 1)):
            text = tool(q, turn)
            n = len(tools)
            lines += [
                f'  use trim{n} = part("{filename(text)}")',
                f"  wall{n} = cut(import: trim{n}, origin: place(origin:[0,0,0],z:[0,0,1],x:[1,0,0]))",
            ]
            tools.append(text)
    return Program("\n".join([*lines, "}", ""]), *tools)


def cap_height(req):
    b = req["b"]
    f = b["frame"]
    h = f["origin"][2]
    require(
        req["a"]["kind"] == "revolve"
        and 2 < h < 7
        and b["kind"] == "box"
        and b["size"] == [10000] * 3
        and f == dict(origin=[-5000, 5000, h], x=[0, 0, -1], y=[1, 0, 0], z=[0, -1, 0])
    )
    return h


def render(req):
    op = req.get("op")
    if req.get("kind") in ("loft", "revolve"):
        return body(req)
    if op == "intersection":
        stock = body(req["a"])
        h = cap_height(req)
        text = (
            stock[:-2] + f"  sketch limit on xy(9) {{ planeCut = rect(30,30) }}\n"
            f"  capped = cut(limit,depth:{num(9-h)})\n}}\n"
        )
        return Program(text, stock.tool, *stock.additional.values())
    if op in ("fillet", "chamfer"):
        f = req["feature"]
        require(f["act"] == op and f["points"] and f["size"] > 0)
        stock = render(req["a"])
        picks = " + ".join("edges(near: " + vec(point) + ")" for point in f["points"])
        text = stock[:-2] + f'  treatment = {op}({picks},{num(f["size"])})\n}}\n'
        return Program(text, stock.tool, *stock.additional.values())
    return source(req)


def audit(record, folder, direct=False):
    """Check each standalone assembly including every shared sector."""
    from replay import lookup
    import re

    def validate(text):
        assert text.startswith("partdown 2\npart ") and text.endswith("}\n")
        assert set(re.findall(r"\b(\w+)\(", text)) <= {
            "place",
            "xy",
            "xz",
            "rect",
            "path",
            "arc",
            "line",
            "polygon",
            "spline",
            "edges",
            "fillet",
            "chamfer",
            "cut",
            "extrude",
            "revolve",
            "loft",
            "part",
        }

    assert lookup(folder)
    name = record["case"]
    steps = record["steps"]
    ops = [s["op"] for s in steps]
    loft = "-loft-caps-" in name
    feature = name.split("-")[0]
    assert feature in ("fillet", "chamfer")
    if loft:
        assert ops == ["loft", feature]
    else:
        assert "-turned-spline-rim-" in name
        assert ops[:-1] in (
            ["revolve", "box", "intersection"],
            ["revolve", "box", "intersection", "box", "union"],
        )
        assert ops[-1] == feature or (feature == "chamfer" and ops[-1] == "chamfer_two")
    files = set()
    for j, s in enumerate(steps, 1):
        assert s["file"] == f'{j:02}-{s["op"]}.part'
        files.add(s["file"])
        text = (folder / s["file"]).read_text()
        validate(text)
        if s["op"] == "box":
            assert not s.get("tool") and "rect(" in text
            continue
        tools = [s["tool"], *s.get("additional_tools", [])]
        assert len(tools) == len(set(tools)) == text.count("cut(import: trim")
        if j == 1 or loft or direct:
            assert len(tools) == 27
        else:
            assert "finish = cut(limit,axis:y,at:0)" in text
            assert ("plate = extrude(base,3)" in text) == (j >= 5)
        for k, tool in enumerate(tools):
            assert f'use trim{k} = part("{tool}")' in text
            if tool in files:
                continue
            files.add(tool)
            source_text = (folder / tool).read_text()
            validate(source_text)
            assert filename(source_text) == tool
            assert source_text.count("spline([") == 1 + int(loft)
            assert (
                "rough = loft([bottom,top])"
                if loft
                else "rough = revolve(section,axis:y,at:0)"
            ) in source_text
            for side in (0, 1):
                assert f"shape{side} = polygon(" in source_text
                assert (
                    f"cut(clip{side}," + ("depth:14)" if loft else "axis:y,at:0)")
                    in source_text
                )
    if loft or direct:
        assert f"treatment = {feature}(edges(near:" in text
    assert files == {f.name for f in folder.glob("*.part")}
