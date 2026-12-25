"""Verify the retained intervals and integral in PartUp issue 88."""

from math import dist, log
from pathlib import Path

from check import bezier, det, read_points, segments


def main():
    folder = Path(__file__).parent / "parabolic"
    errors = []
    for side in (0, 1):
        text = (folder / f"sector{side}.part").read_text()
        profiles = [read_points(l) for l in text.splitlines() if "path(" in l]
        cuts = [read_points(l) for l in text.splitlines() if "polygon(" in l]
        assert len(profiles) == len(cuts) == 2
        for points, k in zip(profiles, (1.04, 0.56)):
            curves = segments(points[:8])
            hull = [p for span in curves for p in span[:3]] + [points[7]]
            assert all(det(a, b) > 0 for a, b in zip(hull, hull[1:]))
            for j, (o, ray, end) in enumerate(cuts):
                assert o == (0, 0) and abs(det(ray, points[3 + j])) < 1e-10
                assert (2 * j - 1) * det(ray, end) > 0
            for t in (0, 1 / 3, 2 / 3, 1):
                x = 4 * (1 - side - t)
                errors.append(dist(bezier(curves[3], t), (k*x, k*(9.92 + 0.005*x*x))))
    assert max(errors) < 1e-11
    print("Maximum station error", max(errors))
    print("Stock volume", 4 * (10 + 9.92 * 8) + 2 / 3 * log(5 / 3))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
