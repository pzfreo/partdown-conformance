"""Measure the two pinned v2 fan leads and optional matching PartUp builds."""
import ast
import hashlib
from math import comb
from pathlib import Path
import re
import sys

import numpy as np
from scipy.integrate import quad
from scipy.interpolate import CubicSpline


def pinned(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected revision of {path}")
    return data.decode()


def entities(text):
    return {int(n): s for n, s in re.findall(r"^#(\d+)=(.*);$", text, re.M)}


def refs(s):
    return [int(n) for n in re.findall(r"#(\d+)", s)]


def xyz(s):
    return np.fromstring(s.split("(")[-1].split(")")[0], sep=",")


def planes(d, faces, ends):
    normals = []
    for face, end in zip(faces, ends, strict=True):
        plane = d[refs(d[face])[-1]]
        if not plane.startswith("PLANE("):
            raise ValueError("Expected planar cap")
        p, z, _ = refs(d[refs(plane)[0]])
        np.testing.assert_allclose(xyz(d[p]), end, atol=1e-10, rtol=0)
        normals.append(xyz(d[z]))
    return np.array(normals)


def compare(folder, d, name, digest, curves, caps):
    src = pinned(folder / name, digest)
    points = np.array(ast.literal_eval(src.split("spline(")[1].split("),")[0]))
    h = np.linalg.norm(np.diff(points, axis=0), axis=1)
    t = np.r_[0., h.cumsum()]
    t /= t[-1]
    rows = []
    previous = None
    for n in curves:
        curve = d[n]
        if "B_SPLINE_CURVE(7," not in curve or "(8,7,7,7,8)" not in curve:
            raise ValueError("Unexpected span structure")
        knots = curve.split("(8,7,7,7,8),(")[1].split(")")[0]
        breaks = np.fromstring(knots, sep=",")
        if previous is not None:
            np.testing.assert_array_equal(breaks, previous)
        previous = breaks
        weights = curve.split("RATIONAL_B_SPLINE_CURVE((")[1].split(")")[0]
        np.testing.assert_array_equal(np.fromstring(weights, sep=","), np.ones(29))
        rows.append([xyz(d[k]) for k in refs(curve)])
    rows = np.array(rows)
    centers = rows.mean(axis=0)
    np.testing.assert_allclose(centers[::7], points, atol=1e-12, rtol=0)
    radii = np.linalg.norm(rows[:, ::7] - points, axis=2)
    np.testing.assert_allclose(radii, 0.35, atol=1e-12, rtol=0)

    # Compare every pole, including those between interpolation sites.
    # A degree-3 span with endpoint derivatives D0,D1 has inner controls
    # P0 + dt*D0/3 and P1 - dt*D1/3. Elevate to degree 7 exactly.
    elevate = np.array([[comb(3, j)*comb(4, i-j)/comb(7, i) if 0 <= i-j <= 4 else 0
                         for j in range(4)] for i in range(8)])
    public = planes(d, caps, points[[0, -1]])
    for bc in ("not-a-knot", "natural"):
        spline = CubicSpline(t, points, bc_type=bc)
        tangent = spline(t, 1)
        errors = []
        for i, dt in enumerate(np.diff(t)):
            a, b = points[i:i+2]
            poles = elevate @ [a, a + dt*tangent[i]/3, b - dt*tangent[i+1]/3, b]
            errors.extend(np.linalg.norm(poles - centers[7*i:7*i+8], axis=1))
        print(name, bc, "maximum centre pole difference (mm)", max(errors))
        if bc == "natural":
            np.testing.assert_allclose(errors, 0., atol=1e-11, rtol=0)
            # The publisher places the STEP breaks by accumulated arc length.
            # The interpolant itself uses the station chord lengths.
            lengths = [quad(lambda u: np.linalg.norm(spline(u, 1)), a, b)[0]
                       for a, b in zip(t, t[1:])]
            arc = np.r_[0., np.cumsum(lengths)]
            np.testing.assert_allclose(previous, arc / arc[-1], atol=1e-12, rtol=0)
            ends = tangent[[0, -1]]
            ends /= np.linalg.norm(ends, axis=1)[:, None]
            np.testing.assert_allclose(public, ends, atol=1e-12, rtol=0)

    if len(sys.argv) == 3:
        built = entities((Path(sys.argv[2]) / name.replace(".part.txt", ".step")).read_text())
        faces = [next(k for k, s in built.items() if s.startswith(f"ADVANCED_FACE('wire.{side}'"))
                 for side in ("start", "end")]
        axes = planes(built, faces, points[[0, -1]])
        angles = np.arctan2(np.linalg.norm(np.cross(public, axes), axis=1),
                            np.abs((public * axes).sum(axis=1)))
        print(name, "cap plane angle differences (degrees)", np.degrees(angles))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    data = entities(pinned(folder / "t318c2.step",
                    "bb8104756879cd9324482fea74b41e6786f46ad7b1f11adea6db4a9b9e13b03c"))
    compare(folder, data, "fan_wire_r.part.txt",
            "e1cadc842cf7bdb73c1d2fc1d4bedd148c27cb2500d134279b9213ca8099967c",
            [9557, 9563, 9571], [9616, 9622])
    compare(folder, data, "fan_wire_k.part.txt",
            "10ead828614d42e7cbc202ae1e73493c8e8bf044060739881f66b44d530e530c",
            [9872, 9878, 9886], [9931, 9937])
