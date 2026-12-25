"""Read transverse gear vertices from the three published STEP solids."""

import ast, csv, re, sys
from math import (
    radians,
    degrees,
    sqrt,
    tan,
    atan,
    atan2,
    cos,
    pi,
    tau,
    hypot,
    remainder,
)
from pathlib import Path
from check import fetch


def vertices(t, root, z):
    entities = dict(re.findall(r"^#(\d+)=(.+);$", t, re.M))
    todo = [str(root)]
    seen = set()
    while todo:
        key = todo.pop()
        if key in seen:
            continue
        seen.add(key)
        row = entities[key]
        links = re.findall(r"#(\d+)", row)
        if row.startswith("VERTEX_POINT("):
            (source,) = links
            x, y, w = ast.literal_eval(entities[source].split("',")[1][:-1])
            if abs(w - z) < 1e-8:
                yield x, y
        else:
            todo.extend(links)


def main():
    cases = list(csv.DictReader(open(Path(__file__).with_name("files.csv"))))
    files = {r["path"]: r for r in cases if r["repository"].endswith("robotic-gripper")}
    text = fetch(files["robotic-gripper.step"])
    for name, n, solid, z in [
        ("sun", 12, 22169, -93),
        ("planet", 18, 27654, -92.5),
        ("ring_gear", 48, 11890, -93.5),
    ]:
        src = fetch(files[f"model/{name}.part.txt"])
        assert f"gear({n}, module: 1 mm" in src and "backlash: 0.08 mm" in src
        inside = n == 48
        R = n / 2
        a = radians(20)
        base = R * cos(a)
        lo = sqrt((23 / base) ** 2 - 1) if inside else 0
        hi = sqrt(((R + (1.25 if inside else 1)) / base) ** 2 - 1)

        def polar(t):
            flank = tan(a) - a - (t - atan(t))
            return base * hypot(1, t), pi / (2 * n) + (
                -flank if inside else flank
            ) - 0.08 / (2 * R)

        sites = [polar(lo + (hi - lo) * i / 4) for i in range(5)]
        if not inside:
            sites.insert(0, (R - 1.25, sites[0][1]))
        counts = {}
        delta = []
        errors = []
        for x, y in vertices(text, solid, z):
            r = hypot(x, y)
            if (name == "planet" and abs(r - 2.55) < 1e-8) or (
                inside and abs(r - 28.9) < 1e-8
            ):
                continue
            i = min(range(len(sites)), key=lambda j: abs(r - sites[j][0]))
            theta = atan2(y, x)
            tooth = round(theta * n / tau)
            phi = remainder(theta, tau / n)
            key = (i, tooth % n, phi > 0)
            assert key not in counts
            counts[key] = 1
            errors.append(abs(r - sites[i][0]))
            delta.append(degrees(abs(phi) - sites[i][1]))
        print(name, len(counts), max(errors), min(delta), max(delta))
        assert len(counts) == 2 * n * len(sites) and max(errors) < 1e-9
        assert max(delta) - min(delta) < 1e-8
        if not inside:
            assert max(map(abs, delta)) < 1e-8


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
