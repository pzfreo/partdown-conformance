"""Check whether the sampled nonrational polynomial spans are straight."""

import csv
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def straight_spans(s):
    """Use degree + 1 exact interior evaluations to test collinearity per span."""
    if set(s) != {"ctrl", "knots", "degree"}:
        raise ValueError("only unweighted splines")
    p = s["degree"]
    controls = s["ctrl"]
    knots = s["knots"]
    if len(knots) != len(controls) + p + 1 or knots != sorted(knots):
        raise ValueError("invalid knot vector")

    def value(i, u):
        # de Boor recursion on [knots[i], knots[i+1]).
        v = controls[i - p : i + 1]
        for level in range(1, p + 1):
            for j in range(p, level - 1, -1):
                left = knots[i - p + j]
                right = knots[i + 1 + j - level]
                t = F(u - left) / F(right - left)
                v[j] = [a + t * (b - a) for a, b in zip(v[j - 1], v[j], strict=True)]
        return v[-1]

    for i in range(p, len(controls)):
        if knots[i] == knots[i + 1]:
            continue
        pts = [
            value(i, knots[i] + (knots[i + 1] - knots[i]) * F(k, p + 2))
            for k in range(1, p + 2)
        ]
        vs = [[x - y for x, y in zip(q, pts[0])] for q in pts[1:]]
        yield all(
            u[a] * v[b] == u[b] * v[a]
            for u, v in combinations(vs, 2)
            for a, b in combinations(range(len(pts[0])), 2)
        )


def inspect(requests, output):
    with (HERE / "inventory.csv").open() as f:
        ids = {
            r["id"]
            for r in csv.DictReader(f)
            if r["family"] == "Spline boundaries" and r["sample"]
        }
    with requests.open() as src, output.open("w") as dst:
        w = csv.writer(dst, lineterminator="\n")
        w.writerow(["id", "kind", "degree", "spans", "straight", "nonlinear"])
        for line in src:
            c = json.loads(line, parse_float=F)
            if c["id"] not in ids:
                continue
            ids.remove(c["id"])
            a = c["a"]
            curve = a.get("path") or a["profile"][0][0]["spline"]
            spans = list(straight_spans(curve))
            w.writerow(
                [
                    c["id"],
                    a["kind"],
                    curve["degree"],
                    len(spans),
                    sum(spans),
                    len(spans) - sum(spans),
                ]
            )
        if ids:
            raise ValueError("missing sample")


if __name__ == "__main__":
    inspect(*map(Path, sys.argv[1:]))
