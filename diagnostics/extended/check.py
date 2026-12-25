"""Recover cubic coefficients from the recorded samples independently of the generator."""

from math import dist, hypot, prod, pi, fsum
from pathlib import Path
import json
import re
import sys


def vector(*terms):
    return tuple(fsum(w * p[k] for w, p in terms) for k in range(2))


def det(a, b):
    return a[0] * b[1] - a[1] * b[0]


def tangent(points):
    # Differentiate the first four point Lagrange polynomial at its start.
    t = [0]
    for a, b in zip(points, points[1:4]):
        t.append(t[-1] + dist(a, b))
    weights = []
    for j in range(4):
        denom = prod(t[j] - t[i] for i in range(4) if i != j)
        weights.append(
            sum(
                prod(-t[i] for i in range(4) if i not in (j, k))
                for k in range(4)
                if k != j
            )
            / denom
        )
    return vector(*zip(weights, points[:4]))


def segments(points, count=8):
    lengths = list(map(dist, points, points[1:]))
    assert len(lengths) == count - 1 and min(lengths) > 0
    slopes = [
        vector((1 / h, b), (-1 / h, a)) for a, b, h in zip(points, points[1:], lengths)
    ]
    # Solve the complete C2 system with endpoint slopes by elimination.
    m = [[0.0] * count for _ in points]
    m[0][0] = m[-1][-1] = 1
    rhs = [tangent(points)]
    for j, (a, b) in enumerate(zip(lengths, lengths[1:])):
        m[j + 1][j : j + 3] = [b, 2 * (a + b), a]
        rhs.append(vector((3 * b, slopes[j]), (3 * a, slopes[j + 1])))
    rhs.append(vector((-1, tangent(points[::-1]))))
    for j in range(count):
        for k in range(count):
            if j != k and m[k][j]:
                q = m[k][j] / m[j][j]
                m[k] = [a - q * b for a, b in zip(m[k], m[j])]
                rhs[k] = vector((1, rhs[k]), (-q, rhs[j]))
    d = [vector((1 / m[j][j], p)) for j, p in enumerate(rhs)]
    return [
        [a, vector((1, a), (h / 3, d[j])), vector((1, b), (-h / 3, d[j + 1])), b]
        for j, (a, b, h) in enumerate(zip(points, points[1:], lengths))
    ]


def read_points(text):
    return [
        tuple(map(float, p.split(","))) for p in re.findall(r"\[([-+.eE\d ,]+)\]", text)
    ]


def bezier(q, t):
    return vector(
        ((1 - t) ** 3, q[0]),
        (3 * t * (1 - t) ** 2, q[1]),
        (3 * t * t * (1 - t), q[2]),
        (t**3, q[3]),
    )


def original(ctrl, t):
    j = min(int(t), 9)
    u = t - j
    return vector(
        *zip(
            [
                (1 - u) ** 3 / 6,
                (4 - 6 * u * u + 3 * u**3) / 6,
                (1 + 3 * u + 3 * u * u - 3 * u**3) / 6,
                u**3 / 6,
            ],
            ctrl[j : j + 4],
        )
    )


def check_cap(path, controls, height, feature):
    # Invert the original spline in height on the two monotone branches.
    text = path.read_text()
    (line,) = [l for l in text.splitlines() if "boundary = path(" in l]
    pts = read_points(line)
    operation = feature and feature["act"]
    picks = feature["points"] if feature else []
    if operation == "chamfer_two":
        picks = picks[:1]
    rounded_right = operation == "fillet" and any(hypot(x, y) > 8 for x, y, z in picks)
    right = pts[-6 if rounded_right else -5]
    bottom = pts[-2][1]
    assert bottom in (0, 9) and pts[-3:-1] == [(14, bottom), (2, bottom)]
    sigma = 1 if bottom == 9 else -1
    limits = []
    for s, p, ray in ((-1, pts[0], pts[-1]), (1, right, pts[-4])):
        lo, hi = (4.0, 6.0) if s < 0 else (7.0, 9.0)
        for _ in range(60):
            t = (lo + hi) / 2
            if s * (original(controls, t)[1] - p[1]) < 0:
                lo = t
            else:
                hi = t
        assert dist(original(controls, t), p) < 1e-11
        assert abs(det((p[0] - 8, p[1] - 5), (ray[0] - 8, ray[1] - 5))) < 1e-11
        assert ray[0] == 8 + s * 6
        limits.append(t)
        matches = [(hypot(x, y), z) for x, y, z in picks if (hypot(x, y) - 8) * s > 0]
        if not matches:
            assert abs(p[1] - height) < 1e-12
            continue
        (edge,) = matches
        assert abs(edge[1] - height) < 1e-12
        if operation != "fillet":
            top = pts[1 if s < 0 else -6]
            planar = wall = feature["size"]
            if operation == "chamfer_two":
                (wall,) = feature["radii"]
                x, y, z = feature["points"][1]
                radius = hypot(x, y)
                if abs(z - height) > 1e-10:
                    # The two wall witnesses lie halfway along opposite spans.
                    station = 6.5 if sigma > 0 else 1.5
                    assert dist(original(controls, station), (radius, z)) < 1e-11
                    assert (height - z) * sigma > 0
                    wall, planar = planar, wall
                else:
                    # On the exposed plate, inside the raised ring's inner rim.
                    assert sigma < 0 and s < 0 and radius < edge[0]
                    assert "plate = extrude(base,3)" in text
            assert dist(top, (edge[0] - s * sigma * planar, height)) < 1e-11
            assert abs(dist(p, edge) - wall) < 1e-11 and sigma * (height - p[1]) > 0
            continue
        top, mid = (pts[1], pts[2]) if s < 0 else (pts[-7], pts[-5])
        radius = feature["size"]
        center = (top[0], height - sigma * radius)
        assert top[1] == height
        assert all(abs(dist(point, center) - radius) < 1e-11 for point in [p, mid, top])
        j = int(t)
        u = t - j
        x, y = [
            (
                (c - a) * (1 - u) ** 2 / 2
                + (d - b) * u**2 / 2
                + 2 * (c - b) * u * (1 - u)
            )
            for a, b, c, d in zip(*controls[j : j + 4])
        ]
        assert abs(x * (center[0] - p[0]) + y * (center[1] - p[1])) < 1e-11
        assert sigma * det((x, y), (center[0] - p[0], center[1] - p[1])) > 0
    assert line.count("arc(") == (len(picks) if operation == "fillet" else 0)
    return (limits[0], limits[1], sigma < 0)


def check(folder, stock, path=None, limits=(0, 10)):
    turn = stock["kind"] == "revolve"
    ctrl = stock["profile"][0][0]["spline"]["ctrl"]

    def normalized(p, scale=1):
        x, y = p
        return ((x - 8) * 3.5, (y - 5) * 3.5) if turn else (x / scale, y / scale)

    ctrl = [normalized(p) for p in ctrl]
    path = path or next(folder.glob("01-*.part"))
    names = re.findall(r'part\("([^"]+)"\)', path.read_text())
    cuts = (
        [limits[0]]
        + [j for j in range(1, 10) if limits[0] < j < limits[1]]
        + [limits[1]]
    )
    upper = len(limits) == 3 and limits[2]
    if upper:
        cuts = (
            [0]
            + list(range(1, int(limits[0]) + 1))
            + [limits[0], limits[1]]
            + list(range(int(limits[1]) + 1, 11))
        )
    times = [
        a + (b - a) * k / 256 for a, b in zip(cuts, cuts[1:]) for k in range(256)
    ] + [cuts[-1]]
    grid = [original(ctrl, t) for t in times]
    k = 0
    errors = []
    for name in names:
        if upper and times[k] == limits[0]:
            k += 256
        text = (folder / name).read_text()
        profiles = [read_points(l) for l in text.splitlines() if "path(" in l]
        assert len(profiles) == (1 if turn else 2)
        for profile, scale in zip(profiles, [1] if turn else [1.04, 0.56]):
            assert len(profile) == 10
            q = [normalized(p, scale) for p in profile]
            pp = segments(q[:8])
            # Every arc lies in a convex angular sector of width < pi.
            hull = [p for seg in pp for p in seg[:3]] + [pp[-1][-1]]
            assert all(det(a, b) > 0 for j, a in enumerate(hull) for b in hull[j + 1 :])
            assert max(hypot(*p) for p in hull) < 16
            for p, o in [(q[0], q[-1]), (q[7], q[8])]:
                assert abs(det(p, o)) < 1e-10 and dist(p, o) < hypot(*o)
            assert abs(det(q[8], q[9])) / dist(q[8], q[9]) > (18 if turn else 33)
            end = min(range(k + 1, len(grid)), key=lambda j: dist(grid[j], q[4]))
            assert (end - 1) // 256 == k // 256
            for t in (0, 1 / 3, 2 / 3, 1):
                errors.append(
                    dist(
                        bezier(pp[3], t),
                        original(ctrl, times[k] + (times[end] - times[k]) * t),
                    )
                )
        for j, line in enumerate(l for l in text.splitlines() if "polygon(" in l):
            center, a, b = map(normalized, read_points(line))
            assert hypot(*center) < 1e-12 and abs(det(q[3 + j], a)) < 1e-10
            sign = 2 * j - 1
            assert sign * det(a, b) > 0 and sign * det(q[7 * j], b) > 0
            assert abs(det(a, b)) / dist(a, b) > (22 if turn else 42)
        k = end
    assert k == len(grid) - 1 and max(errors) < 1e-10
    print(folder.name, len(names), "segments, largest station error", max(errors))


def mass(ctrl):
    area, moment = [], []
    for i in range(10):
        x, y = [
            (
                (a + 4 * b + c) / 6,
                (c - a) / 2,
                (a - 2 * b + c) / 2,
                (-a + 3 * b - 3 * c + d) / 6,
            )
            for a, b, c, d in zip(*ctrl[i : i + 4])
        ]
        for j in (1, 2, 3):
            for k, a in enumerate(x):
                area.append(j * y[j] * a / (j + k))
                for n, c in enumerate(x):
                    moment.append(j * y[j] * a * c / (j + k + n))
    return fsum(area), pi * fsum(moment)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    for line in sys.stdin:
        key, raw = line.split(" ", 1)
        folder = Path(sys.argv[1]) / key
        if not folder.is_dir():
            continue
        p = json.loads(raw)
        cap = None
        while "a" in p:
            if p.get("op") == "intersection":
                cap = p["b"]["frame"]["origin"][2]
            p = p["a"]
        check(folder, p)
        for path in sorted(folder.glob("0[3456]-*.part")):
            if "boundary = path(" not in path.read_text():
                continue
            features = dict(
                line.split(" ", 1)
                for line in Path(sys.argv[2]).read_text().splitlines()
            )
            feature = (
                json.loads(features[key])
                if any(x in path.name for x in ("fillet", "chamfer"))
                else None
            )
            limits = check_cap(path, p["profile"][0][0]["spline"]["ctrl"], cap, feature)
            check(folder, p, path, limits)
        area, vol = mass(p["profile"][0][0]["spline"]["ctrl"])
        print(
            "Stock volume",
            vol if p["kind"] == "revolve" else area * 10 * (1 + 0.6 + 0.36) / 3,
        )
