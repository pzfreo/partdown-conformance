"""Check the central revolution interval against its polynomial, without a CAD kernel."""

from math import dist, pi
from pathlib import Path
import re
import sys
from check import read_points, segments, bezier


def main(step):
    (line,) = [
        l
        for l in Path(__file__).with_suffix(".part").read_text().splitlines()
        if "spline(" in l
    ]
    central = segments(read_points(line)[:8])[3]
    for t in (0, 1 / 3, 2 / 3, 1):
        assert (
            dist(bezier(central, t), (5 + 5 * t, 1 + 3 * t - 4 * t * t + t**3)) < 1e-12
        )
    data = dict(
        re.findall(r"#(\d+)\s*=\s*([^;]+);", step.read_text().replace("\n", ""))
    )
    (meridian,) = {
        re.search(r"#(\d+)", v)[1]
        for v in data.values()
        if v.startswith("SURFACE_OF_REVOLUTION(")
        and data[re.search(r"#(\d+)", v)[1]].startswith("B_SPLINE_CURVE_WITH_KNOTS(")
    }
    refs, knotlist = re.fullmatch(
        r"B_SPLINE_CURVE_WITH_KNOTS\('',3,\(([^)]+)\),"
        r"\.UNSPECIFIED\.,\.F\.,\.F\.,\(4,1,1,1,1,1,1,4\),\(([^)]+)\),\.UNSPECIFIED\.\)",
        data[meridian],
    ).groups()
    poles = [
        tuple(map(float, data[k].split("(")[-1][:-2].split(",")))
        for k in re.findall(r"#(\d+)", refs)
    ]
    knots = list(map(float, knotlist.split(",")))
    values = [(x - knots[3]) / (knots[4] - knots[3]) for x in knots]
    errors = []
    for j, pole in enumerate(poles[3:7], 1):
        a, b, c = values[j : j + 3]
        q = (
            5 + 5 * (a + b + c) / 3,
            0,
            1 + a + b + c - 4 * (a * b + a * c + b * c) / 3 + a * b * c,
        )
        errors.append(dist(q, pole))
    assert len(errors) == 4 and max(errors) < 1e-12
    print("Largest polar control error", max(errors))
    print(
        "Volume",
        50
        * pi
        * sum(a * (1 / (i + 1) + 1 / (i + 2)) for i, a in enumerate([6, 3, -4, 1])),
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main(Path(sys.argv[1]))
