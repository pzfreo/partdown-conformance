"""Check hose interpolation against published STEP surfaces. No compiler required."""

from pathlib import Path
from math import dist, comb
import ast, csv, hashlib, re, sys


def fetch(row):
    b = row["blob"]
    data = (Path(sys.argv[1]) / b).read_bytes()
    assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == b
    return data.decode()


def sample(rows, t, knots):
    i = next(i for i, v in enumerate(knots[1:]) if v >= t - 1e-13)
    u = (t - knots[i]) / (knots[i + 1] - knots[i])

    def at(row):
        return tuple(
            sum(comb(7, j) * (1 - u) ** (7 - j) * u**j * x for j, x in enumerate(axis))
            for axis in zip(*row[7 * i : 7 * i + 8])
        )

    boundary = list(map(at, rows))
    center = tuple(sum(x) / 3 for x in zip(*boundary))
    return center, [dist(center, q) for q in boundary]


def surfaces(text):
    pts = {
        k: ast.literal_eval("(" + v + ")")
        for k, v in re.findall(r"#(\d+)=CARTESIAN_POINT\('',\(([^)]+)\)\)", text)
    }
    for line in text.splitlines():
        if "B_SPLINE_SURFACE(2,7," not in line or "WITH_KNOTS((3,2,3)" not in line:
            continue
        ids = re.findall(r"#(\d+)", line)
        ctrl = [pts[k] for k in ids[1:]]
        n = len(ctrl) // 5
        assert 5 * n == len(ctrl)
        fields = re.findall(r"\(([^()]*)\)", line.split("WITH_KNOTS(")[1])
        knots = list(map(float, fields[3].split(",")))
        assert n == 7 * (len(knots) - 1) + 1
        assert list(map(int, fields[1].split(","))) == [8] + [7] * (len(knots) - 2) + [
            8
        ]
        weights = re.findall(
            r"\(([^()]*)\)", line.split("RATIONAL_B_SPLINE_SURFACE(")[1]
        )
        for j in (0, 2, 4):
            w = list(map(float, weights[j].split(",")))
            assert len(w) == n and all(abs(x - 1) < 1e-12 for x in w)
        yield ids[0], [ctrl[i * n : (i + 1) * n] for i in (0, 2, 4)], knots


def main():
    records = list(csv.DictReader(open(Path(__file__).with_name("files.csv"))))
    seen = set()
    for row in records:
        if not re.fullmatch("model/hose(_near|_far)?.part.txt", row["path"]):
            continue
        src = fetch(row)
        assert row["kind"] == "partdown 3" and "partdown 3" in src
        d = float(re.search(r"param d = ([.\d]+) mm", src)[1])
        wall = re.search(r"wall: ([.\d]+) mm", src)
        points = ast.literal_eval(
            re.search(r"spline\((\[.*?\])\)", src)[1].replace(" mm", "")
        )
        (step,) = [
            r
            for r in records
            if r["repository"] == row["repository"] and r["kind"] == "STEP"
        ]
        times = [0]
        for a, b in zip(points, points[1:]):
            times.append(times[-1] + dist(a, b))
        for label, rows, knots in surfaces(fetch(step)):
            values = [sample(rows, x / times[-1], knots) for x in times]
            errors = [dist(p, v[0]) for p, v in zip(points, values)]
            if errors[0] > 1:
                continue

            def nearest(p, t):
                a, b = max(0, t - 0.035), min(1, t + 0.035)

                def err(x):
                    return dist(sample(rows, x, knots)[0], p)

                for _ in range(64):
                    l, r = (2 * a + b) / 3, (a + 2 * b) / 3
                    if err(l) < err(r):
                        b = r
                    else:
                        a = l
                return err((a + b) / 2)

            near = [nearest(p, x / times[-1]) for p, x in zip(points, times)]
            inner = label == "1752"
            radius = d / 2 - (float(wall[1]) if inner else 0)
            residual = max(abs(v - radius) for _, radii in values for v in radii)
            mid = max(
                abs(v - radius)
                for a, b in zip(knots, knots[1:])
                for v in sample(rows, (a + b) / 2, knots)[1]
            )
            print(
                row["path"],
                label,
                len(points),
                radius,
                "station",
                max(near),
                "radius",
                residual,
                mid,
            )
            seen.add(label)
            assert max(near) < 1e-8
            assert max(residual, mid) < 5e-8
    assert seen == {"42866", "40713", "820", "1752"}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
