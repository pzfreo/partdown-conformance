"""Independent contact checks for the eight direct 0.2.19 crossed-cylinder builds."""
import ast
import gzip
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy.interpolate import BSpline
from scipy.special import ellipeinc


def contacts(path):
    # Only the pinned writer's single cubic-by-quadratic round surface.
    text = path.read_text()
    face, = re.findall(r"ADVANCED_FACE\('solid2\.round',\([^)]*\),#(\d+),", text)
    surface, = re.findall(rf"^#{face}=(.*);$", text, re.M)
    if 'B_SPLINE_SURFACE(3,2,' not in surface:
        raise ValueError("Unexpected round surface")
    points = dict(re.findall(r"#(\d+)=CARTESIAN_POINT\('',\((.*?)\)", text))
    rows = re.findall(r'\(#(\d+),#(\d+),#(\d+)\)', surface)
    poles = np.array([[ast.literal_eval(points[i]) for i in row] for row in rows])
    data = surface.split('B_SPLINE_SURFACE_WITH_KNOTS(')[1].split(',.UNSPECIFIED.')[0]
    mult, transverse, knots, ends = ast.literal_eval(data)
    if transverse != (3, 3) or ends != (0., 1.):
        raise ValueError("Expected a clamped transverse span")
    weights = ast.literal_eval(surface.split('RATIONAL_B_SPLINE_SURFACE(')[1]
                               .split(') REPRESENTATION_ITEM')[0])
    np.testing.assert_array_equal(np.array(weights)[:, [0, 2]], np.ones((len(rows), 2)))
    t = np.repeat(knots, mult)
    # Clamping and unit boundary weights reduce the two sides to ordinary cubics.
    return BSpline(t, poles[:, [0, 2]], 3)(np.linspace(t[3], t[-4], 101))


def check(case, path):
    feature = case['feature']
    box = case['a']['a']
    xmax = box['frame']['origin'][0] + box['size'][0]
    limit = np.pi / 2 if xmax == 5 else np.pi
    start, stop = feature['size'], feature['radii'][0]
    if feature['points'][1][0] != 0:
        start, stop = stop, start

    p = contacts(path)
    if p[0, 0, 0] > p[-1, 0, 0]:
        p = p[::-1]
    np.testing.assert_allclose(p[0], 0., atol=1e-8, rtol=0)
    end = [[5, -5, 5+stop], [5, -5-stop, 5]] if xmax == 5 else [[10, 0, 0]] * 2
    np.testing.assert_allclose(p[-1], end, atol=1e-8, rtol=0)
    # Swap and negate y,z on the second cylinder. Avoid collapsed ends.
    x, y, z = p[1:-1, 0].T
    a, b, c = p[1:-1, 1].T
    np.testing.assert_allclose([x, y, z], [a, -c, -b], atol=1e-8, rtol=0)
    x, y, z = np.vstack([p[1:-1, 0], np.column_stack([a, -c, -b])]).T
    theta = np.arctan2(-y, 5-x)
    radius = 5 * (z / -y - 1)
    # Invert the normal-plane condition. Contact and edge angles generally differ.
    phi = theta.copy()
    u, v, q = np.sin(theta), np.cos(theta), 5 / (5+radius)
    for _ in range(6):
        s, c = np.sin(phi), np.cos(phi)
        phi -= (2*c*u - s*v - q*s*c) / (-2*s*u - c*v - q*(c*c-s*s))
    s, c = np.sin(phi), np.cos(phi)
    np.testing.assert_allclose(2*c*u - s*v - q*s*c, 0., atol=1e-12, rtol=0)
    if not ((phi > 0) & (phi < limit)).all():
        raise ValueError("Inverted station outside edge")
    # Edge speed is 5 sqrt(2) sqrt(1 - sin²(phi)/2). Constant cancels.
    wanted = start + (stop-start) * ellipeinc(phi, 0.5) / ellipeinc(limit, 0.5)
    return np.max(abs(np.hypot(x-5, y)-5)), np.max(abs(radius-wanted))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    with gzip.open('results/frozen/report.json.gz') as source:
        cases = [r for r in json.load(source)['cases']
                 if r['family'] == 'fillet-variable-dies-out-where-its-faces-touch']
    if len(cases) != 8:
        raise ValueError("Unexpected frozen inventory")
    errors = [check(r, root / r['id'] / 'step-01.step') for r in cases]
    print('Maximum cylinder and radius-law residuals (mm)', *np.max(errors, axis=0))
