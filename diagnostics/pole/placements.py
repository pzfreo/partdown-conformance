"""Compare the recorded placements with the original constructors."""

import json
from math import dist
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "diagnostics"), str(ROOT / "observed"), str(ROOT / "suite")]
from projected.check import check, parse, cross, dot
from families.pole import audit
from protocol import digest
from replay import lookup


def inputs(which):
    with (ROOT / "target" / ("pole-" + which)).open() as f:
        return {i: json.loads(msg) for i, msg in (s.split(" ", 1) for s in f)}


def frame(line):
    args = parse(re.search(r"place\((.*?)\)", line)[1])
    o, z, x = args[:3], args[3:6], args[6:]
    return o, [x, cross(z, x), z]


def pole(text, a):
    f = a["frame"]
    origin, axes = frame(text.splitlines()[2])
    yield dist(origin, [x - 0.5 * y for x, y in zip(f["origin"], f["z"])])
    for x, k in zip(axes, "xyz"):
        yield dist(x, f[k])
    for l in text.splitlines():
        if "cut(import:" not in l:
            continue
        o, basis = frame(l)
        # The cutter placement maps points in world space back to the stock frame.
        for x in (0, 2, 5, 8):
            for s, t in ((x, 0), (0, x), (-x, 0), (0, -x)):
                q = (s, t, x * x / 8)
                p = [
                    f["origin"][j] + sum(v * f[k][j] for v, k in zip(q, "xyz"))
                    for j in range(3)
                ]
                yield dist(q, [o[j] + dot(p, col) for j, col in enumerate(zip(*basis))])


def prism(text, folder, p):
    o, basis = frame(text.splitlines()[2])
    h = p["height"]
    f = p["frame"]
    yield dist(o, [x + h * y for x, y in zip(f["origin"], f["z"])])
    for v, k, s in zip(basis, "xyz", (1, -1, -1)):
        yield dist(v, [s * x for x in f[k]])
    controls = p["profile"][0][0]["spline"]["ctrl"]
    # Express the supplied world poles in the independently recovered basis.
    points = []
    for x, y in reversed(controls):
        radial = [x * i + y * j for i, j in zip(f["x"], f["y"])]
        points.append([dot(radial, u) for u in basis[:2]])
    expected = dict(
        frame=dict(origin=o, x=basis[0], y=basis[1], z=basis[2]),
        profile=[[dict(spline=dict(ctrl=points))]],
        height=h,
    )
    yield check(text, folder, expected)


def main(folder):
    first, second = inputs("first"), inputs("second")
    errors = []
    for index in sorted((folder / "cases").glob("*/index.json")):
        case = index.parent
        i = case.name
        record = json.loads(index.read_text())
        audit(record, case)
        entries = lookup(case)
        for p in (first[i], second[i]):
            text = (case / entries[digest(p)]["file"]).read_text()
            if p["kind"] == "revolve":
                errors.extend(pole(text, p))
            if p["kind"] == "extrude":
                errors.extend(prism(text, case, p))
    assert errors and max(errors) < 1e-9
    print(folder, "largest residual", max(errors))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main(Path(sys.argv[1]))
