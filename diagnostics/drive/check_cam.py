"""Integrate the public cam control net and the recorded keyed bore."""

import json
from math import asin, dist, fsum, hypot, pi
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "diagnostics"))
from projected.check import check, parse


def area(controls):
    # Rows of the uniform cubic basis in ascending powers, scaled by six.
    basis = ((1, 4, 1, 0), (-3, 0, 3, 0), (3, -6, 3, 0), (-1, 3, -3, 1))
    total = []
    for k in range(len(controls) - 3):
        span = controls[k : k + 4]
        coeff = [
            [sum(x * y for x, y in zip(row, axis)) / 6 for row in basis]
            for axis in zip(*span)
        ]
        x, y = coeff
        for i in range(4):
            for j in range(1, 4):
                total.append(j * (x[i] * y[j] - y[i] * x[j]) / (2 * (i + j)))
    return fsum(total)


def main(folder):
    key, raw = sys.stdin.readline().split(" ", 1)
    assert folder.name == key
    stock = json.loads(raw)
    points = stock["profile"][0][0]["spline"]["ctrl"]
    assert len(points) == 19 and points[:3] == points[-3:]
    t = stock["height"]
    stages = [
        (folder / name).read_text()
        for name in ("01-extrude.part", "03-union.part", "05-difference.part")
    ]
    assert all(b.startswith(a[:-2]) for a, b in zip(stages, stages[1:]))
    error = check(stages[0], folder, stock)
    hub = float(re.search(r"circle\(r:([^,]+)", stages[1])[1])
    height = float(re.search(r"extrude\(plan1,([^)]+)", stages[1])[1])
    profile = re.search(r"r2_0 = path\((.*)\)", stages[2])[1]
    (tip, y), (u, w), (a, v), (b, c), (left, d) = [
        parse(x) for x in re.findall(r"\[([^\]]+)\]", profile)
    ]
    radius = -left
    assert (
        max(
            abs(q)
            for q in (tip - u, y + w, v - w, c + w, a - b, d, hypot(a, w) - radius)
        )
        < 1e-12
    )
    assert 0 < w < radius < tip and hypot(tip, w) < hub
    # Each span lies beyond its most inward projected control on the
    # radial axis through the second control. This bounds the hub.
    for i in range(16):
        x, y = points[i + 1]
        assert min((x * u + y * v) / hypot(x, y) for u, v in points[i : i + 4]) > hub
    bore = radius**2 * (pi - asin(w / radius)) + a * w + 2 * w * (tip - a)
    volume = area(points) * t + pi * hub**2 * height - bore * (t + height)
    print("Maximum station error", error, "volume", volume)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
