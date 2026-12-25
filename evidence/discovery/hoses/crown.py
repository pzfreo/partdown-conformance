"""Check the 75 crown stations, chord knots and boundary derivatives of published #3940."""

from pathlib import Path
from check import fetch
import ast, csv, math, re, sys


def point(i, j):
    x, y = 130 * (j / 7 - 1), 26 * (i - 2)
    q = -37 - x
    return (x, y, 29 - 7 / 156 * (q + math.sqrt(q * q + 200)) - 1.8 * (y / 42) ** 2)


def chord(points):
    a = [0]
    for x, y in zip(points, points[1:]):
        a.append(a[-1] + math.sqrt(math.dist(x, y)))
    return [v / a[-1] for v in a]


def spline(row, k, t):
    if t == k[-1]:
        return row[-1]
    knots = [0] * 3 + k + [1] * 3
    w = [float(a <= t < b) for a, b in zip(knots, knots[1:])]
    for d in range(1, 4):

        def term(i, x):
            h = knots[i + d] - knots[i]
            return w[i] * x / h if h else 0

        w = [
            term(i, t - knots[i]) + term(i + 1, knots[i + d + 1] - t)
            for i in range(len(w) - 1)
        ]
    assert len(w) == len(row)
    return tuple(math.fsum(a * b for a, b in zip(w, axis)) for axis in zip(*row))


def jumps(controls, k):
    # Repeated differences of the clamped spline control polygon.
    dd = controls
    kk = [0] * 3 + k + [1] * 3
    for degree in (3, 2, 1):
        dd = [
            [degree * (b - a) / (kk[i + degree + 1] - kk[i + 1]) for a, b in zip(x, y)]
            for i, (x, y) in enumerate(zip(dd, dd[1:]))
        ]
        kk = kk[1:-1]
    return [math.dist(x, y) for x, y in zip(dd, dd[1:])]


def main():
    records = [
        r
        for r in csv.DictReader(open(Path(__file__).with_name("files.csv")))
        if r["path"].startswith("console-lid/")
    ]
    (src,) = [fetch(r) for r in records if r["path"].endswith("/lid.part.txt")]
    assert "partdown 2" in src and "cut(surface: crown" in src
    (t,) = [fetch(r) for r in records if r["path"].endswith("/console-lid.step")]
    assert "#13185=ADVANCED_FACE('',(#13184),#3940," in t
    net = re.search(
        r"#3940=B_SPLINE_SURFACE_WITH_KNOTS\('',3,3,(.*?),\.UNSPECIFIED\.,\.F\.,\.F\.,\.F\.,(.*?),\.UNSPECIFIED\.",
        t,
    )
    indices = ast.literal_eval(net[1].replace("#", ""))
    a, b, u, v = ast.literal_eval(net[2])
    assert a == (4, 1, 1, 1, 4) and b == (4,) + (1,) * 13 + (4,)
    u, v = list(u), list(v)
    pts = {
        int(k): ast.literal_eval("(" + s + ")")
        for k, s in re.findall(r"#(\d+)=CARTESIAN_POINT\('',\(([^)]+)\)\)", t)
    }
    grid = [[pts[k] for k in row] for row in indices]
    data = [[point(i, j) for j in range(15)] for i in range(5)]
    err = []
    ends = []
    knots = []
    interior = []
    for rows, k, other, samples in [
        (grid, v, u, data),
        (list(zip(*grid)), u, v, list(zip(*data))),
    ]:
        for z, p in zip(other, samples):
            controls = [spline(col, other, z) for col in zip(*rows)]
            knots.append(math.dist(chord(p), k))
            err.extend(math.dist(x, spline(controls, k, t)) for t, x in zip(k, p))
            steps = jumps(controls, k)
            ends.extend([steps[0], steps[-1]])
            interior.extend(steps[1:-1])
    print(
        "maximum knot, point, end jump and minimum interior jump",
        max(knots),
        max(err),
        max(ends),
        min(interior),
    )
    assert len(err) == 150 and len(ends) == 40
    assert max(knots) < 1e-14 and max(err) < 1e-11 and max(ends) < 1e-7
    assert min(interior) > 1e-5


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
