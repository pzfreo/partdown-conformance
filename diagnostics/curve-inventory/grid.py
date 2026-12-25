"""Test two direct sampling conventions against the observed crown parameterization."""

import csv
from fractions import Fraction as F
from pathlib import Path
from math import dist
import json, sys
from rulings import basis, slabs


def greville(k):
    return [sum(k[i + 1 : i + 4]) / 3 for i in range(len(k) - 4)]


def at(k, t):
    j = next(i for i, (a, b) in enumerate(zip(k, k[1:])) if a < b and a <= t <= b)
    return [sum(c * t**i for i, c in enumerate(row)) for row in basis(tuple(k), j)]


def grid(p):
    u, v = [[F(x) for x in p[key]] for key in ("knots_u", "knots_v")]
    h = [list(map(F, r)) for r in p["heights"]]
    gx, gy = greville(u), greville(v)

    def value(x, y):
        return sum(
            a * b * z
            for a, row in zip(at(u, x), h, strict=True)
            for b, z in zip(at(v, y), row, strict=True)
        )

    err = max(abs(z - value(x, y)) for x, row in zip(gx, h) for y, z in zip(gy, row))
    mixed = max(
        abs(z - h[i][0] - h[0][j] + h[0][0])
        for i, row in enumerate(h)
        for j, z in enumerate(row)
    )

    def spread(lines, axis):
        knots = []
        for line in lines:
            s = [0]
            for a, b in zip(line, line[1:]):
                s.append(s[-1] + dist(a, b) ** 0.5)
            knots.append([t / s[-1] for t in s])
        return max(
            max(max(col) - min(col), max(abs(t - base) for t in col))
            for base, col in zip(axis, zip(*knots))
        )

    w, d = p["size"]
    samples = [[(w * x, d * y, float(value(x, y))) for y in gy] for x in gx]
    return (
        float(err),
        float(mixed),
        float(spread(zip(*samples), gx)),
        float(spread(samples, gy)),
    )


def main():
    ids = {
        r["id"]
        for r in csv.DictReader(open(Path(__file__).with_name("rulings.csv")))
        if r["linear_in_v"] == "0"
    }
    out = []
    for line in sys.stdin:
        key, raw = line.split(" ", 1)
        if key in ids:
            (p,) = slabs(json.loads(raw))
            out.append((key, *grid(p)))
    assert len(out) == len(ids) == 79
    write = csv.writer(sys.stdout, lineterminator="\n")
    write.writerow(
        [
            "id",
            "pole_height_error",
            "mixed_difference",
            "u_parameter_error",
            "v_parameter_error",
        ]
    )
    write.writerows(sorted(out))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
