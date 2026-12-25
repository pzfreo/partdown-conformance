"""Independent non-scoring check of the round 66 union's horn face."""
from fractions import Fraction as F
from math import atan2, dist, hypot, sqrt, tau
from pathlib import Path
import re
import sys

R = 3.6802404769975348
O = (-9.238782206049514, -26.37047344658316, -24.98086935840155)
D = (0.2994524206366138, 0.7116063780905106, 0.635566369811822)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    return [a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3)]


def sub(a, b):
    return [x-y for x, y in zip(a, b)]


def square(p):
    q = [0]*(2*len(p)-1)
    for i, a in enumerate(p):
        for j, b in enumerate(p):
            q[i+j] += a*b
    return q


def variations(signs):
    nonzero = [x > 0 for x in signs if x]
    return sum(a != b for a,b in zip(nonzero, nonzero[1:]))


def horn_roots(origin, axis):
    # Exact rational polynomial for the serialized frame, including
    # the normalization of the axis. Coefficients use ascending powers.
    w, d, a = (list(map(F, v)) for v in (sub(O, origin), D, axis))
    length = [dot(w,w), 2*dot(w,d), dot(d,d)]
    height2 = square([dot(w,a), dot(d,a)])
    p = square(length)
    for i in range(3):
        p[i] -= 4*F(R)**2*(length[i]-height2[i]/dot(a,a))
    chain = [p, [i*p[i] for i in range(1,len(p))]]
    while len(chain[-1]) > 1:
        rem, divisor = chain[-2][:], chain[-1]
        while len(rem) >= len(divisor):
            scale = rem[-1]/divisor[-1]
            for i, x in enumerate(reversed(divisor)):
                rem[-1-i] -= scale*x
            while rem and not rem[-1]:
                rem.pop()
        assert rem
        chain.append([-x for x in rem])
    assert variations(q[0] for q in chain)-variations(q[-1] for q in chain) == 2

    def value(t):
        return sum(x*F(t)**i for i,x in enumerate(p))

    for lo, hi in [(31, 32), (41, 42)]:
        assert value(lo)*value(hi) < 0
        for _ in range(55):
            mid = (lo+hi)/2
            if value(lo)*value(mid) <= 0:
                hi = mid
            else:
                lo = mid
        yield (lo+hi)/2


def winding(curves, uv):
    # Each clamped cubic span and the corresponding control polygon
    # segment lie in the same four-point hull. Exclude the query from
    # every such hull by the stronger axis-aligned box test.
    loop = []
    for curve in curves:
        for i in range(len(curve)-3):
            assert any(not min(col) <= x <= max(col)
                       for x, col in zip(uv, zip(*curve[i:i+4])))
        if loop:
            assert dist(loop[-1], curve[0]) < 1e-8
        loop.extend(curve)
    assert dist(loop[-1], loop[0]) < 1e-8
    rays = [sub(p, uv) for p in loop]
    turns = sum(atan2(x*b-y*a, x*a+y*b)
                for (x,y),(a,b) in zip(rays, rays[1:]+rays[:1]))/tau
    assert abs(turns-round(turns)) < 1e-10
    return round(turns)


def main(path):
    step = Path(path).read_text()
    assert "#23=TOROIDAL_SURFACE('',#22,3.6802404769975348,3.6802404769975348)" in step
    assert "#2800=EDGE_LOOP('',(#247,#942,#2799))" in step
    points = {int(i): list(map(float, coords.split(','))) for i,coords in
              re.findall(r"#(\d+)=(?:CARTESIAN_POINT|DIRECTION)\('',\(([^)]+)", step)}
    curves = []
    for number in (178, 723, 2202):
        match = re.search(rf"#{number}=B_SPLINE_CURVE_WITH_KNOTS\('',3,\(([^)]+)\),"
                          r"\.UNSPECIFIED\.,\.F\.,\.F\.,\(([^)]+)\)", step)
        ids = list(map(int, re.findall(r"#(\d+)", match[1])))
        assert list(map(int, match[2].split(','))) == [4]+[1]*(len(ids)-4)+[4]
        curves.append([points[i] for i in reversed(ids)])
    axis, ex = points[20], points[21]
    ey = cross(axis, ex)
    for t, expected in zip(horn_roots(points[19], axis), (0, -1), strict=True):
        point = [o+t*d for o,d in zip(O,D)]
        x,y,z = [dot(sub(point, points[19]), a) for a in (ex,ey,axis)]
        uv = atan2(y,x) % tau, atan2(z,hypot(x,y)-R) % tau - tau
        offset = sub(point, points[24])
        h = dot(offset, points[25])
        clearance = 2.1240381201940877 - sqrt(dot(offset, offset)-h*h)
        turns = winding(curves, uv)
        print(f"t={t:.12f} height={h:.9f} radial clearance={clearance:.9f} winding={turns}")
        assert 0 < h < 14.720961907990139
        assert turns == expected and (clearance > 0) == (turns == -1)


if __name__ == "__main__":
    main(sys.argv[1])
