"""Diagnostic restricted to verified STEP geometry for a Z-aligned round-ended cylinder."""

from math import hypot, pi, sqrt, tau

from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.TopAbs import TopAbs_FACE, TopAbs_FORWARD, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS


def section(shape):
    def close(a, b):
        assert len(a) == len(b) and all(abs(x - y) < 1e-9 for x, y in zip(a, b)), (a, b)

    ex = TopExp_Explorer(shape, TopAbs_FACE)
    planes = []
    torus = cylinder = None
    while ex.More():
        face = TopoDS.Face_s(ex.Current())
        s = BRepAdaptor_Surface(face)
        typ = s.GetType().name
        bounds = [
            s.FirstUParameter(),
            s.LastUParameter(),
            s.FirstVParameter(),
            s.LastVParameter(),
        ]
        if typ == "GeomAbs_Plane":
            p = s.Plane()
            close(p.Axis().Direction().Coord(), (0, 0, 1))
            planes.append((p.Location().Coord(), bounds, face.Orientation()))
        elif typ == "GeomAbs_Cylinder":
            assert cylinder is None and face.Orientation() == TopAbs_FORWARD
            cylinder = s.Cylinder()
            cb = bounds
        elif typ == "GeomAbs_Torus":
            assert torus is None and face.Orientation() == TopAbs_FORWARD
            torus = s.Torus()
            close(bounds, [0, tau, 0, pi / 2])
        else:
            raise ValueError(typ)
        ex.Next()
    a, r = torus.MajorRadius(), torus.MinorRadius()
    z = torus.Location().Z()
    R = cylinder.Radius()
    assert a > 0 and r > 0 and z > 0
    close(cylinder.Location().Coord(), (0, 0, 0))
    close(torus.Location().Coord(), (0, 0, z))
    for s in (torus, cylinder):
        close(s.Axis().Direction().Coord(), (0, 0, 1))
    close(cb, [0, tau, 0, z])
    close([R], [a + r])
    assert len(planes) == 2
    for (point, box, direction), radius, h, orientation in zip(
        sorted(planes), [R, a], [0, z + r], [TopAbs_REVERSED, TopAbs_FORWARD]
    ):
        close(point, [0, 0, h])
        close(box, [-radius, radius, -radius, radius])
        assert direction == orientation

    def side(p):
        x, y, h = p
        rho = hypot(x, y)
        if h < 0 or h > z + r:
            return "TopAbs_OUT"
        bound = R if h <= z else a + sqrt(max(0, r * r - (h - z) ** 2))
        return "TopAbs_IN" if rho <= bound else "TopAbs_OUT"

    return side
