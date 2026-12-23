"""Rewrite the pinned static and shared Partdown inputs. No expected geometry is read by rewrite()."""

import itertools
import math
import re
from dataclasses import dataclass, replace
from decimal import Decimal as D
from decimal import getcontext

getcontext().prec = 55
V = r"\[[^\]]+\]"
PLANES = {"xy": (0, 1, 2, 1), "xz": (0, 2, 1, -1), "yz": (1, 2, 0, 1)}
SYMBOL = {"+": "+", "-": "-", "&": "&"}


class Gap(Exception):
    pass


class RepeatedVertex(Gap):
    """A touching outline may be expressible as separate sweeps."""


class NeedsSeparateFrames(Gap):
    """Retry the original history with individually supported sketches."""


def num(v):
    return format(v, "f") if isinstance(v, D) and v else str(v) if v else "0"


def vec(x, y):
    return f"[{num(x)},{num(y)}]"


def pair(s):
    return tuple(map(D, s[1:-1].split(",")))


def rect(w, h, x, y):
    return f"rect({num(w)},{num(h)},center:{vec(x, y)})"


def circle(r, x, y):
    return f"circle(r:{num(r)},center:{vec(x, y)})"


def arc(a, b, p):
    return f"path({vec(*a)},arc({vec(*b)},through:{vec(*p)}))"


def combine(a, op, b):
    return (a, op, b)


def sketch(i, plane, offset, region):
    # Each assignment has at most one binary operator. No precedence policy.
    lines = []

    def emit(r):
        if isinstance(r, tuple):
            expr = emit(r[0]) + " " + r[1] + " " + emit(r[2])
        else:
            expr = r
        name = f"r{i}_{len(lines)}"
        lines.append(f"    {name} = {expr}")
        return name

    emit(region)
    if len(lines) > 500:
        raise Gap("No compact observed region expression")
    return [f"  sketch plan{i} on {plane}({num(offset)}) {{", *lines, "  }"]


def cross(a, b):
    return tuple(
        a[(i + 1) % 3] * b[(i + 2) % 3] - a[(i + 2) % 3] * b[(i + 1) % 3]
        for i in range(3)
    )


def axis(v):
    if sum(map(abs, v)) != 1 or max(map(abs, v)) != 1:
        raise NeedsSeparateFrames("Oblique placement would change world geometry")
    return next(i for i, c in enumerate(v) if c)


def plane_for(z):
    j = axis(z)
    return next(k for k, v in PLANES.items() if v[2] == j)


def primitives(expr):
    a = re.fullmatch(r"rect\(([^,]+),([^,]+),center:(.+)\)", expr)
    if a:
        return "box", D(a[1]), D(a[2]), *pair(a[3])
    a = re.fullmatch(r"circle\(([rd]):([^,)]+)(?:,center:(.+))?\)", expr)
    if a:
        return (
            "disc",
            D(a[2]) / (2 if a[1] == "d" else 1),
            *(pair(a[3]) if a[3] else (D(0), D(0))),
        )
    return None


def convex(points, radii=None):
    # Intersect a bounding rectangle with the inward half-disc of each
    # supporting line. Its arc is beyond the whole box, only the chord cuts.
    if len(points) < 3 or len(set(points)) != len(points):
        raise RepeatedVertex("Repeated or degenerate polygon vertex")

    def sub(a, b):
        return a[0] - b[0], a[1] - b[1]

    def det(a, b):
        return a[0] * b[1] - a[1] * b[0]

    # When equal rounds consume a short bevel, form a single tangent
    # arc on the two surviving supports. Require its disk inside the bevel.
    if radii and sum(bool(r) for r in radii) == 2:
        n = len(points)
        for i, r in enumerate(radii):
            if not r or radii[(i + 1) % n] != r:
                continue
            a, b, c, d = [points[j % n] for j in range(i - 1, i + 3)]
            u, v = sub(b, a), sub(d, c)
            den = det(u, v)
            if not den:
                continue
            scale = det(sub(c, b), v) / den
            q = (b[0] + scale * u[0], b[1] + scale * u[1])

            def norm(z):
                return (z[0] ** 2 + z[1] ** 2).sqrt()

            u, v = [tuple(t / norm(z) for t in z) for z in (u, v)]
            center = tuple(k + r * (j - h) / abs(det(u, v)) for k, j, h in zip(q, v, u))
            if all(
                orient(x, y, center) >= r * norm(sub(x, y)) - D("1e-22")
                for x, y in zip(points, points[1:] + points[:1])
            ):
                return convex(
                    [q] + [points[j % n] for j in range(i + 2, i + n)],
                    [r] + [0] * (n - 2),
                )
    edges = list(zip(points, points[1:] + points[:1]))
    area = sum(det(a, b) for a, b in edges)
    if not area:
        raise Gap("Degenerate polygon")
    sign = 1 if area > 0 else -1
    xs, ys = zip(*points)
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    region = rect(w, h, min(xs) + w / 2, min(ys) + h / 2)
    for a, b in edges:
        dx, dy = sub(b, a)
        if any(sign * det((dx, dy), sub(p, a)) < 0 for p in points):
            if radii:
                region = outline(points)
                break
            raise Gap("Concave corner radius")
        if not dx or not dy:
            continue
        f = 2 * (w + h) / max(abs(dx), abs(dy))
        tx, ty = dx * f, dy * f
        region = combine(
            region,
            "&",
            arc(
                (a[0] - tx, a[1] - ty),
                (a[0] + tx, a[1] + ty),
                (a[0] - sign * ty, a[1] + sign * tx),
            ),
        )
    if radii:
        # Remove each wedge between its tangent chord and the two original
        # sides, then restore the circular segment bounded by the same chord.
        for i, (p, r) in enumerate(zip(points, radii, strict=True)):
            if not r:
                continue

            def unit(t, p=p):
                x, y = sub(t, p)
                length = (x * x + y * y).sqrt()
                return x / length, y / length

            a, b = unit(points[i - 1]), unit(points[(i + 1) % len(points)])
            dot = a[0] * b[0] + a[1] * b[1]
            if abs(dot) >= 1:
                raise Gap("Degenerate corner")
            d = r * ((1 + dot) / (1 - dot)).sqrt()

            def along(v, k, p=p):
                return p[0] + v[0] * k, p[1] + v[1] * k

            j, k = along(a, d), along(b, d)
            mid = along(
                unit((p[0] + a[0] + b[0], p[1] + a[1] + b[1])),
                r * ((2 / (1 - dot)).sqrt() - 1),
            )
            # At a reflex corner fill the wedge and remove its segment.
            reflex = sign * orient(points[i - 1], p, points[(i + 1) % len(points)]) < 0
            if reflex and dot != 0:
                raise Gap("Non-right reflex corner")
            region = combine(region, "+" if reflex else "-", convex([p, j, k]))
            region = combine(region, "-" if reflex else "+", arc(j, k, mid))
    return region


def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def outline(points):
    # Ear clipping keeps the residual polygon connected. Add the ears back
    # in reverse order, so each new triangle shares a full boundary edge.
    if len(set(points)) != len(points):
        raise RepeatedVertex("Repeated polygon vertex")
    if sum(orient((0, 0), a, b) for a, b in zip(points, points[1:] + points[:1])) < 0:
        points = points[::-1]
    if all(orient(points[i - 2], points[i - 1], p) >= 0 for i, p in enumerate(points)):
        return convex(points)
    if len(points) > 60:
        raise Gap("Complex concave profile")
    for i, b in enumerate(points):
        a, c = points[i - 1], points[(i + 1) % len(points)]
        if orient(a, b, c) <= 0:
            continue
        if any(
            min(orient(a, b, t), orient(b, c, t), orient(c, a, t)) >= 0
            for t in points
            if t not in (a, b, c)
        ):
            continue
        return combine(outline(points[:i] + points[i + 1 :]), "+", convex([a, b, c]))
    raise Gap("Non-simple boundary")


def curved(expr, point):
    # Replace every straight run with the boundary of the chord polygon,
    # then add or remove the exact circular segments, retaining through points.
    start = re.match(r"path\((" + V + r")", expr)[1]
    pts = [point(*pair(start))]
    arcs = []
    for m in re.finditer(r"(line|arc)\((" + V + r")(?:,through:(" + V + r"))?\)", expr):
        end = point(*pair(m[2]))
        if m[1] == "arc":
            arcs.append((pts[-1], end, point(*pair(m[3]))))
        pts.append(end)
    if len(pts) != expr.count("arc(") + expr.count("line(") + 1:
        raise Gap("Unrecognised curve path")
    if max(abs(a - b) for a, b in zip(pts[0], pts[-1])) < D("1e-12"):
        pts.pop()
        # One arc and its closing chord already form a complete R047
        # region. Keep the authored through point, including major arcs.
        if len(pts) == 2 and len(arcs) == 1:
            return arc(*arcs[0])
    if len(pts) < 3:
        raise Gap("Insufficient chord vertices")
    if len(pts) > 60 and arcs:
        # R048a: retain the ordered absolute stations instead of ear
        # clipping a large chord polygon. Only through arcs are mapped.
        return re.sub(V, lambda m: vec(*point(*pair(m[0]))), expr)
    winding = sum(orient((0, 0), a, b) for a, b in zip(pts, pts[1:] + pts[:1]))
    region = outline(pts)
    for a, b, c in arcs:
        region = combine(
            region, "+" if winding * orient(a, b, c) < 0 else "-", arc(a, b, c)
        )
    return region


def profile(expr, point, swap=False):
    if " - " in expr:
        first, *others = expr.split(" - ")
        region = profile(first, point, swap)
        for child in others:
            region = combine(region, "-", profile(child, point, swap))
        return region
    p = primitives(expr)
    if p and p[0] == "box":
        _, w, h, x, y = p
        return rect(*((h, w) if swap else (w, h)), *point(x, y))
    if p:
        _, r, x, y = p
        return circle(r, *point(x, y))
    if expr.startswith("polygon("):
        coords, _, corners = expr[8:-1].partition(",corner:")
        pts = [point(*pair(v)) for v in re.findall(V, coords[1:-1])]
        return convex(pts, pair(corners)) if corners else outline(pts)
    if expr.startswith("path(") and "line(" not in expr:
        return re.sub(V, lambda m: vec(*point(*pair(m[0]))), expr)
    if expr.startswith("path("):
        return curved(expr, point)
    raise Gap("Mixed line and arc section")


@dataclass
class Tool:
    op: str
    plane: str
    low: D
    high: D
    region: object
    axis_at: D | None = None
    ball: tuple | None = None


def parse(s, call):
    support, expr = re.fullmatch(r"  sketch \w+ on (.+?) \{ \w+ = (.+) \}", s).groups()
    op = "&" if "outside:true" in call else "-" if "= cut(" in call else "+"

    if support.startswith("xz("):
        if "axis:y" not in call:
            raise Gap("Unexpected section")
        off = D(support[3:-1])
        at = D(call.split("at:")[1].split(",")[0].rstrip(")"))
        ball = None
        if expr.startswith("path(") and expr.count("arc(") == 1 and "line(" not in expr:
            a, b, c = map(pair, re.findall(V, expr))
            if (
                a[0] == b[0] == at
                and c[0] > at
                and abs((a[1] + b[1]) / 2 - c[1]) < D("1e-10")
                and abs((b[1] - a[1]) / 2 - (c[0] - at)) < D("1e-10")
            ):
                ball = (at, -off, c[1], (b[1] - a[1]) / 2)
        return Tool(op, "xz", off, off, profile(expr, lambda x, y: (x, y)), at, ball)
    o, z, x = map(pair, re.findall(V, support))
    plane = plane_for(z)
    u, v, w, sign = PLANES[plane]
    if "axis:" in call:
        raise NeedsSeparateFrames("Rotated meridian")
    if not expr.startswith("circle(") or " - " in expr or "center:" in expr:
        axis(x)
    y = cross(z, x)

    def point(a, b):
        return tuple(o[k] + x[k] * a + y[k] * b for k in (u, v))

    region = profile(expr, point, bool(x[v]))
    height = D(re.search(r"(?:depth:|extrude\(\w+,)([^,)]+)", call)[1])
    start = sign * o[w]
    end = start + height * sign * z[w]
    return Tool(op, plane, min(start, end), max(start, end), region)


def meridian(ts):
    # Spherical profiles can be revolved about any diameter.
    if all(t.ball for t in ts):
        varying = [j for j in range(3) if len({t.ball[j] for t in ts}) > 1]
        if len(varying) > 1:
            raise NeedsSeparateFrames("No common principal axis for spherical operations")
        j = varying[0] if varying else 2
        plane = ("xy", "xy", "xz")[j]
        u, v, w, sign = PLANES[plane]
        k = u if j == v else v
        at = ts[0].ball[k]

        def half(t):
            r = t.ball[3]

            def xy(a, b):
                return (a, b) if j == u else (b, a)

            return arc(
                xy(t.ball[j] - r, at), xy(t.ball[j] + r, at), xy(t.ball[j], at + r)
            )

        region = half(ts[0])
        for t in ts[1:]:
            region = combine(region, t.op, half(t))
        return plane, sign * ts[0].ball[w], region, "x" if j == u else "y", at
    if not all(
        t.plane == "xz" and t.axis_at == ts[0].axis_at and t.low == ts[0].low
        for t in ts
    ):
        raise NeedsSeparateFrames("No common axis for rotary Boolean")
    region = ts[0].region
    for t in ts[1:]:
        region = combine(region, t.op, t.region)
    return "xz", ts[0].low, region, "y", ts[0].axis_at


def finish_tool(ts, finish):
    if len(ts) != 1 or ts[0].axis_at is not None:
        raise Gap("Compound finish")
    t = ts[0]
    p = primitives(t.region) if isinstance(t.region, str) else None
    if not p:
        raise Gap("Finish on a shaped profile")
    r = D(finish.split(",")[-1].split(":")[-1].rstrip(")"))
    top = ".top" in finish
    if "shell(" in finish:
        if p[0] == "box":
            _, w, h, x, y = p
            inside = rect(w - 2 * r, h - 2 * r, x, y)
        else:
            _, rad, x, y = p
            inside = circle(rad - r, x, y)
        return ts + [
            Tool(
                "-",
                t.plane,
                t.low + (r if top else 0),
                t.high - (0 if top else r),
                inside,
            )
        ]
    if p[0] != "disc" or t.plane != "xy":
        raise Gap("Noncircular rim finish")
    _, radius, x, y = p
    pts = [(x, t.low), (x + radius, t.low), (x + radius, t.high), (x, t.high)]
    rs = [0, r if ".bottom" in finish else 0, r if top else 0, 0]
    if "chamfer(" in finish:
        pts = [
            q
            for i, (a, b) in enumerate(pts)
            for q in (
                [(a, b)]
                if not rs[i]
                else ([(a - r, b), (a, b + r)] if i == 1 else [(a, b - r), (a - r, b)])
            )
        ]
        rs = None
    return [Tool("+", "xz", -y, -y, convex(pts, rs), x)]


def principal_rewrite(text, reject=False):
    if reject:
        raise Gap("Required rejection has no observed invalid-input contract")
    rows = text.splitlines()[2:-1]
    finish = rows.pop() if len(rows) % 2 else None
    ts = [parse(s, call) for s, call in zip(rows[::2], rows[1::2], strict=True)]
    if finish and "shell(" in finish and isinstance(ts[0].region, tuple):
        # A rounded rectangular pocket is the inward parallel outline.
        expr = rows[0].split("section = ")[1].split(" }")[0]
        coords = [pair(a) for a in re.findall(V, expr)]
        if (
            expr.count("arc(") != 4
            or expr.count("line(") != 4
            or not expr.startswith("path(")
            or not expr.endswith("]))")
        ):
            raise Gap("Nonrectangular shell")
        wall = D(finish.split("wall:")[1][:-1])
        xs, ys = zip(*coords)
        x, y = min(xs), min(ys)
        w, h = max(xs) - x, max(ys) - y
        r = coords[0][1] - y
        if max(
            abs(x),
            abs(y),
            abs(coords[0][0]),
            abs(coords[1][0] - r),
            abs(coords[4][1] - r),
            abs(coords[7][0] - w + r),
            abs(coords[10][1] - h + r),
        ) > D("1e-11"):
            raise Gap("Nonuniform shell radii")
        t = ts[0]
        if t.plane != "xy" or ".top" not in finish:
            raise Gap("Shell placement")
        pts = [(wall, wall), (w - wall, wall), (w - wall, h - wall), (wall, h - wall)]
        inner = convex(pts, [max(D(0), r - wall)] * 4)
        ts.append(Tool("-", "xy", t.low + wall, t.high, inner))
    elif finish:
        rims = re.fullmatch(
            r"  finish = fillet\(edges\(body0\.bottom \+ body0\.top,body0\.sides\),(\d+(?:\.\d+)?)\)",
            finish,
        )
        if rims and len(ts) == 1 and isinstance(ts[0].region, tuple):
            t = ts[0]
            height = t.high - t.low
            if t.plane != "xy" or t.axis_at is not None or not 0 < D(rims[1]) * 2 < height:
                raise Gap("Unresolved rim selection or meeting rounds")
            lines = text.splitlines()[:2] + sketch(0, "xy", t.low, t.region)
            lines.append(f"  body0 = extrude(plan0,{num(height)})")
            lines.append(f"  finish = fillet(edges(body0.start + body0.end,body0.sides),{rims[1]})")
            return "\n".join(lines + ["}", ""])
        ts = finish_tool(ts, finish)
    if (
        len(ts) > 2
        and ts[-1].axis_at is not None
        and all(t.op == "+" and t.axis_at is None for t in ts[:-1])
        and ts[-1].op == "+"
    ):
        ts = [ts[-1]] + ts[:-1]
    # A stack of contiguous rectangular levels is the common outer prism
    # minus the unused footprint in each layer. Apply the sphere first.
    if (
        len(ts) > 2
        and ts[-1].ball
        and ts[-1].op in ("-", "&")
        and all(
            t.plane == "xy"
            and t.op == "+"
            and isinstance(t.region, str)
            and t.region.startswith("rect(")
            for t in ts[:-1]
        )
        and all(a.high == b.low for a, b in itertools.pairwise(ts[:-1]))
    ):
        levels, ball = ts[:-1], ts[-1]
        boxes = [primitives(t.region) for t in levels]
        xmin = min(x - w / 2 for _, w, h, x, y in boxes) - 1
        xmax = max(x + w / 2 for _, w, h, x, y in boxes) + 1
        ymin = min(y - h / 2 for _, w, h, x, y in boxes) - 1
        ymax = max(y + h / 2 for _, w, h, x, y in boxes) + 1
        cx, cy, cz, r = ball.ball
        radius = (
            abs(cx)
            + abs(cy)
            + abs(xmin)
            + abs(xmax)
            + abs(ymin)
            + abs(ymax)
            + 2 * r
            + 1
        )
        lo, hi = levels[0].low, levels[-1].high
        if ball.op == "-":
            pad = abs(cz - lo) + abs(cz - hi) + 2 * r
            env = rect(radius, hi - lo + 2 * pad, cx + radius / 2, (lo + hi) / 2)
            start = replace(
                ball, op="+", region=combine(env, "-", ball.region), ball=None
            )
        else:
            start = replace(ball, op="+")
        prism = rect(xmax - xmin, ymax - ymin, (xmin + xmax) / 2, (ymin + ymax) / 2)
        ts = [start, Tool("&", "xy", lo, hi, prism)]
        big = rect(
            xmax - xmin + 2, ymax - ymin + 2, (xmin + xmax) / 2, (ymin + ymax) / 2
        )
        ts.extend(
            replace(t, op="-", region=combine(big, "-", t.region)) for t in levels
        )
    if len(ts) == 2 and ts[1].axis_at is not None and ts[0].axis_at is None:
        a, b = ts
        if b.op in ("+", "&"):
            ts = [replace(b, op="+"), replace(a, op=b.op)]
        elif (
            a.plane == "xy"
            and isinstance(a.region, str)
            and (p := primitives(a.region))
            and p[0] == "disc"
            and (p[2], p[3]) == (b.axis_at, -b.low)
            and not b.ball
            and not (
                "polygon(" in rows[2]
                and max(
                    pair(v)[0] for v in re.findall(V, rows[2].split("polygon([")[1])
                )
                >= p[1] + p[2]
            )
        ):
            ts = [
                Tool(
                    "+",
                    "xz",
                    b.low,
                    b.low,
                    rect(p[1], a.high - a.low, p[2] + p[1] / 2, (a.low + a.high) / 2),
                    p[2],
                ),
                b,
            ]
        elif (
            a.plane == "xy"
            and isinstance(a.region, str)
            and (p := primitives(a.region))
            and p[0] in ("box", "disc")
            and b.plane == "xz"
        ):
            # A \ B = (E \ B) intersect A, for any cylinder E containing A.
            # Bound the radial distance of every corner by its L1 distance.
            x, y = p[-2:]
            w, h = (p[1] / 2, p[2] / 2) if p[0] == "box" else (p[1], p[1])
            axis_x = b.axis_at
            radius = 2 * (abs(x - axis_x) + abs(y + b.low) + w + h)
            pad = a.high - a.low
            envelope = rect(radius, 3 * pad, axis_x + radius / 2, (a.high + a.low) / 2)
            ts = [
                Tool("+", "xz", b.low, b.low, combine(envelope, "-", b.region), axis_x),
                replace(a, op="&"),
            ]
    if (
        len(ts) == 2
        and ts[1].op == "&"
        and ts[0].axis_at is None
        and ts[1].axis_at is None
        and ts[0].plane == ts[1].plane
    ):
        a, b = ts
        lo, hi = max(a.low, b.low), min(a.high, b.high)
        if hi <= lo:
            raise Gap("Empty axial overlap")
        ts = [replace(a, low=lo, high=hi), replace(b, low=lo, high=hi)]
    out = ["partdown 2", 'part "Benchmark" {']
    n = 0
    while n < len(ts) and ts[n].axis_at is not None:
        n += 1
    if n:
        plane, off, region, ax, at = (
            meridian(ts[:n])
            if n > 1
            else (ts[0].plane, ts[0].low, ts[0].region, "y", ts[0].axis_at)
        )
        out += sketch(0, plane, off, region)
        out.append(f"  body0 = revolve(plan0,axis:{ax},at:{num(at)})")
    for i, t in enumerate(ts[n:], n):
        if t.axis_at is not None:
            raise NeedsSeparateFrames("Rotary operation after prismatic stock")
        out += sketch(i, t.plane, t.high if t.op == "-" else t.low, t.region)
        h = num(t.high - t.low)
        if t.op == "+":
            call = f"extrude(plan{i},{h})"
        elif t.op == "-":
            call = f"cut(plan{i},depth:{h})"
        else:
            call = f"cut(plan{i},outside:true)"
        out.append(f"  body{i} = {call}")
        if t.op == "&" and not (
            i == 1
            and ts[0].axis_at is None
            and ts[0].plane == t.plane
            and (ts[0].low, ts[0].high) == (t.low, t.high)
        ):
            for side, value in [("below", t.low), ("above", t.high)]:
                out.append(f"  {side}{i} = cut({side}:{t.plane}({num(value)}))")
    if "angle:" in text:
        if len(ts) != 1 or ts[0].plane != "xz" or ts[0].axis_at != 0 or ts[0].low != 0:
            raise Gap("Partial turn outside the XY sector construction")
        # Intersect a full turn with the required angular sector. Both
        # half-discs contain the entire profile projection on their curved side.
        deg = D(text.split("angle:")[1].split(" deg")[0])
        if not 0 < deg < 360:
            raise Gap("Signed or multiple turns")
        radius = 4 * max(abs(x) for p in re.findall(V, text) for x in pair(p))
        if "circle(" in text:
            radius += 4 * D(text.split("circle(r:")[1].split(",")[0])
        t = math.radians(float(deg))
        x, y = map(D, map(str, (math.cos(t), math.sin(t))))
        if deg in (90, 180, 270):
            x, y = {90: (0, 1), 180: (-1, 0), 270: (0, -1)}[deg]
        front = arc((-radius, 0), (radius, 0), (0, radius))
        back = arc(
            (-radius * x, -radius * y),
            (radius * x, radius * y),
            (radius * y, -radius * x),
        )
        sector = (
            front if deg == 180 else combine(front, "&" if deg < 180 else "+", back)
        )
        out += sketch(1, "xy", 0, sector)
        out.append("  body1 = cut(plan1,outside:true)")
    return "\n".join(out + ["}", ""])


def frame(s):
    m = re.fullmatch(rf"place\(origin:({V}),z:({V}),x:({V})\)", s)
    if not m:
        raise Gap("Needs explicit origin, z and x")
    o, z, x = map(pair, m.groups())
    if any(len(v) != 3 or not all(a.is_finite() for a in v) for v in (o, z, x)):
        raise Gap("Invalid frame triple")

    def dot(v, w):
        return sum(a * b for a, b in zip(v, w))

    # Filter for roundoff in authored orthonormal frames, not a language tolerance.
    if max(abs(dot(z, z) - 1), abs(dot(x, x) - 1), abs(dot(z, x))) > D("1e-12"):
        raise Gap("Nonorthonormal axes need inferred normalization or projection")
    return o, z, x


def placed(text):
    rows = text.splitlines()[2:-1]
    if len(rows) % 2:
        raise Gap("Finish on placed stock")
    pairs = list(zip(rows[::2], rows[1::2]))
    if any("angle:" in c for _, c in pairs):
        raise Gap("Partial revolution (R079)")
    # Preserve the previous canonical order for a single revolution
    # among linear additions. R079a allows other rotary histories in order.
    if sum("revolve(" in c for _, c in pairs) == 1 and all(
        "cut(" not in c for _, c in pairs
    ):
        pairs.sort(key=lambda t: "revolve(" not in t[1])
    out = text.splitlines()[:2]
    n = 0

    def emit(support, region, action):
        nonlocal n
        lines = sketch(n, "xy", 0, region)
        lines[0] = lines[0].replace("xy(0)", support)
        out.extend(lines)
        out.append(f"  body{n} = " + action.replace("PLAN", f"plan{n}"))
        n += 1

    for s, c in pairs:
        support, expr = re.fullmatch(
            r"  sketch \w+ on (.+?) \{ \w+ = (.+) \}", s
        ).groups()
        if "place(" in support:
            frame(support)
        region = profile(expr, lambda u, v: (u, v))
        action = re.sub(r"\b(?:plan\d+|first|second)\b", "PLAN", c.split(" = ")[1])
        if "axis:" in action:
            if not re.fullmatch(
                r"(?:revolve\(PLAN,axis:y,at:-?\d+(?:\.\d+)?"
                r"|cut\(PLAN,axis:y,at:-?\d+(?:\.\d+)?(?:,outside:true)?)\)",
                action,
            ):
                raise Gap("Unsupported rotary options (R079)")
            emit(support, region, action)
            continue
        if "outside:true" not in action:
            emit(support, region, action)
            continue
        m = re.fullmatch(r"cut\(PLAN,from:0,depth:([0-9.]+),outside:true\)", action)
        if not m:
            raise Gap("Unresolved intersection")
        h = D(m[1])
        # The source prism spans [0,h]. Within a box enclosing all stock,
        # remove the complement of its footprint and both axial caps.
        # Sum absolute input lengths to bound translations, radii and sweeps.
        if not primitives(expr):
            raise Gap("Intersection needs bounded primitive")
        span = 4 * sum(
            abs(D(v))
            for v in re.findall(r"(?<![A-Za-z0-9])[-]?[0-9]+(?:\.[0-9]+)?", text)
        )
        box = rect(2 * span, 2 * span, 0, 0)
        # Clip the ends first on previously pocketed stock. Removing
        # the side wall first can leave a thin web on a coincident cap.
        if n > 1:
            emit(support, box, f"cut(PLAN,depth:{num(span)})")
            emit(support, box, f"cut(PLAN,from:-{num(span + h)},depth:{num(span)})")
        first = n == 1
        emit(
            support,
            combine(box, "-", region),
            f"cut(PLAN,from:-{num(h)},depth:{num(h)})",
        )
        if first:
            emit(support, box, f"cut(PLAN,depth:{num(span)})")
            emit(support, box, f"cut(PLAN,from:-{num(span + h)},depth:{num(span)})")
    return "\n".join(out + ["}", ""])


def split_touching_prism(text):
    """Emit two extrusions for lobes sharing a sharp vertex."""
    rows = text.splitlines()
    if len(rows) != 5:
        raise Gap("Compound touching profile")
    m = re.fullmatch(
        r"  sketch plan0 on (place\(.+\)) \{ section = polygon\(\[(.+?)\](?:,corner:(" + V + r"))?\) \}",
        rows[2],
    )
    h = re.fullmatch(r"  body0 = extrude\(plan0,(\d+(?:\.\d+)?)\)", rows[3])
    if not m or not h:
        raise Gap("Unsupported touching profile")
    frame(m[1])
    pts = list(map(pair, re.findall(V, m[2])))
    rs = pair(m[3]) if m[3] else [0] * len(pts)
    if len(pts) - len(set(pts)) != 1 or len(rs) != len(pts):
        raise Gap("Need exactly one shared corner")
    i, j = next(
        (i, j) for i, j in itertools.combinations(range(len(pts)), 2)
        if pts[i] == pts[j]
    )
    if rs[i] or rs[j]:
        raise Gap("Rounded shared corner")
    lobes = range(i, j), [*range(j, len(pts)), *range(i)]
    # Require opposite quadrants about the contact. A repeated point
    # alone need not indicate two independent additive regions.
    for axis_index in (0, 1):
        intervals = []
        for indices in lobes:
            coords = [pts[k][axis_index] for k in indices]
            intervals.append((min(coords), max(coords)))
        a, b = sorted(intervals)
        if a[1] != b[0]:
            raise Gap("Overlapping lobe bounds")
    out = rows[:2]
    for n, indices in enumerate(lobes):
        region = convex([pts[k] for k in indices], [rs[k] for k in indices])
        lines = sketch(n, "xy", 0, region)
        lines[0] = lines[0].replace("xy(0)", m[1])
        out.extend(lines)
        out.append(f"  body{n} = extrude(plan{n},{h[1]})")
    return "\n".join(out + ["}", ""])


def rewrite(text, reject=False):
    try:
        return principal_rewrite(text, reject)
    except NeedsSeparateFrames:
        return placed(text)
    except RepeatedVertex:
        return split_touching_prism(text)
