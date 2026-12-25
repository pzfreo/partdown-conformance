"""Recover each active interval from the samples and certify discarded heights."""

from math import dist, pi
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "extended"))
from check import bezier, read_points, segments


def verify():
    errors = []
    for j, (a, b) in enumerate(((0, 2), (2, 5), (5, 8))):
        text = (HERE / f"trim{j}.part").read_text()
        n, index = (8, 3) if j else (7, 0)
        samples = read_points(text.splitlines()[2])
        curve = segments(samples[:n], n)
        low, high = a * a / 8, b * b / 8
        if j:
            assert f"low on xy({low})" in text and "cut(low,depth:20)" in text
            assert all(y <= low for seg in curve[:index] for x, y in seg)
        else:
            assert samples[-2:] == [(12, -1), (0, -1)]
        if j < 2:
            assert f"cut(high,depth:{20-high})" in text
        assert all(y >= high for seg in curve[index + 1 :] for x, y in seg)
        assert all(0 <= x < 12 for seg in curve for x, y in seg)
        for t in (0, 1 / 3, 2 / 3, 1):
            x = a + t * (b - a)
            errors.append(dist(bezier(curve[index], t), (x, x * x / 8)))
    assert max(errors) < 1e-11
    print("Largest station error", max(errors))
    for z in (8, 0.01, 0.0001, 0.000001):
        print("Height", z, "volume", 4 * pi * z * z)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    verify()
