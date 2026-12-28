"""Check two pinned publisher exports in local coordinates. See PROVENANCE.md."""
import hashlib
from pathlib import Path
import re
import sys

import numpy as np
from scipy.interpolate import BSpline


def source(name, digest):
    data = (Path(sys.argv[1]) / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected revision of {name}")
    return data.decode()


def entities(name, digest):
    text = source(name, digest)
    return {int(n): s for n, s in re.findall(r"^#(\d+)=(.*);$", text, re.M)}


def refs(s):
    return list(map(int, re.findall(r"#(\d+)", s)))


def xyz(s):
    return np.fromstring(s.split("(")[-1].split(")")[0], sep=",")


def cam():
    # Source dimensions and the first station are on lines 15–29.
    source("web.part.txt", "9bddfe56fa57d4b7f1b1ddcef3d764ca976627c144d5742a469a2083189db15b")
    d = entities("web.step", "40beea59702fbecf9423e0d224655176811daef668e141975878de37346acbce")
    planes = []
    shell, = refs(d[32997])
    for face in refs(d[shell]):
        support = d[refs(d[face])[-1]]
        if support.startswith("PLANE("):
            p, axis, _ = refs(d[refs(support)[0]])
            if abs(xyz(d[axis])[0]) > 1 - 1e-12:
                planes.append(xyz(d[p])[0])
    levels = np.unique(np.round(planes, 10))
    np.testing.assert_allclose(levels, [-4, -3.1, -0.9, 0.9, 3.1, 4], atol=1e-10, rtol=0)

    # The offset normal in the YZ plane is slightly tilted at the seam.
    pairs = []
    for s in d.values():
        if s.startswith("VERTEX_POINT"):
            x, y, z = xyz(d[refs(s)[0]])
            if abs(y) < 0.03 and z > 10:
                pairs.append((abs(x), np.hypot(y, z - 17)))
    expected = [(0.9, 2.25), (3.1, 2.25), (3.1, 3.1), (4, 3.1)]
    np.testing.assert_allclose(sorted(np.round(pairs, 10).tolist()),
                               sorted(map(list, expected * 4)), atol=1e-9, rtol=0)
    print("Cam seam vertices", len(pairs), "axial planes (mm)", levels)


def dimension(expr, d, c):
    # Parse only the published profile's additive terms, without evaluating code.
    total = 0
    for term in expr.replace(" mm", "").replace(" ", "").replace("-", "+-").split("+"):
        if term:
            sign = -1 if term.startswith("-") else 1
            key = term.lstrip("-")
            values = {"c": c, "d": d, "d/2": d / 2}
            total += sign * (values[key] if key in values else float(key))
    return total


def headrest():
    src = source("headrest.part.txt", "495391f76d607d2e868b1c744d576143ffaf0da7a736c662aec3c558d7178f47")
    frame = source("seat_back_frame.part.txt", "4322da00f42dd97ed2bd9514f768e23ce13b9c09d782b04f5d35bc5de1b6b717")
    d = entities("51-seats-and-belts.step", "a5a36ab18e2814b70e9bd73dfd0c202b395686b96b4ecbce76b69d464dec35f0")
    # Local face support, before assembly placement. Its last column repeats the seam.
    # Follow the product definition to the face rather than matching by degree.
    for parent, child in [(104735, 104734), (104737, 104735), (104738, 104737),
                          (104745, 104738), (104745, 104746), (104746, 105264),
                          (105264, 105263), (105263, 105219), (105219, 104897)]:
        if child not in refs(d[parent]):
            raise ValueError(f"Missing STEP link {parent} to {child}")
    s = d[104897]
    if not s.startswith("B_SPLINE_SURFACE_WITH_KNOTS('',3,3,"):
        raise ValueError("Expected bicubic support")
    poles = np.array([xyz(d[k]) for k in refs(s)]).reshape(13, 11, 3)
    mu, mv, u, v = [np.fromstring(a, sep=",") for a in re.findall(r"\(([\d.,]+)\)", s)[-4:]]

    def basis(mult, knots):
        full = np.repeat(knots, mult.astype(int))
        return BSpline.design_matrix(knots, full, 3).toarray()

    points = np.einsum("ij,kl,jlm->ikm", basis(mu, u), basis(mv, v), poles)
    params = dict(re.findall(r"param (\w+) = (\d+)", frame))
    angle = np.deg2rad(float(params["slope"]))
    pivot = [float(params["pivot_y"]), float(params["pivot_z"])]
    sin, cos = np.sin(angle), np.cos(angle)
    points[:, :, 1:] = (points[:, :, 1:] - pivot) @ [[sin, -cos], [cos, sin]]
    origin = float(re.search(r"\[(\d+) mm \+ dx,", src)[1])
    stations = re.findall(r"profile\((-?\d+) mm, (\d+) mm, (\d+) mm\)", src)
    row = re.findall(r"r\(dx, ([^,]+), ([^)]+)\)", src)
    supplied = np.array([[[origin + x, dimension(a, delta, c), dimension(b, delta, c)]
                          for a, b in row] for x, delta, c in np.array(stations, dtype=float)])
    error = np.linalg.norm(points - supplied, axis=2)
    np.testing.assert_allclose(error, np.zeros((11, 9)), atol=1e-9, rtol=0)
    print("Headrest max station error (mm)", error.max(), "control net", poles.shape[:2])


if __name__ == "__main__":
    cam()
    headrest()
