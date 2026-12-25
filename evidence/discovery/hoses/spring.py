"""Check spatial path placement and handedness of the published compensator."""

import csv, math, sys
from pathlib import Path
from check import fetch, sample, surfaces


def main():
    rows = [
        r
        for r in csv.DictReader(open(Path(__file__).with_name("files.csv")))
        if r["repository"].endswith("02-destacking")
    ]
    (part,) = [r for r in rows if r["path"] == "model/compensator.part.txt"]
    (step,) = [r for r in rows if r["kind"] == "STEP"]
    assert "partdown 3" in fetch(part)
    label, ctrl, knots = next(
        item for item in surfaces(fetch(step)) if item[0] == "36613"
    )
    errors = []
    radii = []
    angles = []
    for j in range(169):
        t = j / 168
        c, r = sample(ctrl, t, knots)
        a = math.tau * t * 4.2
        errors.append(
            math.dist(c, (7 * math.cos(a), 7 * math.sin(a), 53 + 5.5 * 4.2 * t))
        )
        phase = math.atan2(c[1], c[0])
        angles.append(abs(math.remainder(a - phase, math.tau)))
        radii.append(max(abs(x - 1.1) for x in r))
        if j in (0, 168):
            print(j, c, r)
    print(label, max(errors), max(radii), max(angles))
    assert max(errors) < 1.1e-9 and max(radii) < 2e-10 and max(angles) < 4e-11


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
