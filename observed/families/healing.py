"""Exact face extensions for the isolated trial, in local radius and height."""

from decimal import Decimal
from math import atan2, hypot, pi, tau

from worker import Gap, place, source, validate
from solids import local
from translate import vec


def meridian(p):
    if p.get("kind") != "revolve" or p["angle"] != tau or len(p["profile"]) != 1:
        raise Gap("need a single full turn")
    loop = p["profile"][0]
    if len(loop) == 3 and "arc" in loop[0] and "line" in loop[1]:
        arc = loop[0]["arc"]
        r = arc["radius"]
        (w, h), end = loop[1]["line"]
        if (
            arc["center"] == [0, 0] and arc["start"] == -pi / 2
            and w > 0 and 0 < h < r and w*w + h*h == r*r
            and arc["sweep"] == atan2(h, w) + pi / 2
            and end == [0, h] and loop[2].get("line") == [end, [0, -r]]
        ):
            return "cap", r, w, h, 0, 0
    if len(loop) in (6, 8) and all("line" in e for e in loop):
        v = [e["line"][0] for e in loop]
        r, h = v[2]
        w, t = v[4]
        top = v[-1][1]
        boss = len(v) == 6
        expected = [[0, 0], [r, 0], [r, h], [w, h], [w, t]]
        if not boss:
            expected.extend([[r, t], [r, top]])
        expected.append([0, top])
        if (
            0 < w < r and 0 < h < t and (top == t if boss else top > t)
            and v == expected
            and [e["line"][1] for e in loop] == v[1:] + v[:1]
        ):
            return "boss" if boss else "groove", r, w, h, t, top
    raise Gap("unrecognised meridian")


def heal(p, points):
    kind, r, w, h, t, top = meridian(p)
    # Only resolve roundoff in world-to-local witness coordinates.
    eps = 1e-8
    faces = []
    for point in points:
        x, y, z = local(p, point)
        rho = hypot(x, y)
        if kind == "cap" and abs(z-h) < eps and rho < w-eps:
            faces.append("cap")
        elif kind != "cap" and abs(rho-w) < eps and h+eps < z < t-eps:
            faces.append("wall")
        elif kind == "boss" and abs(z-t) < eps and rho < w-eps:
            faces.append("lid")
        elif kind == "groove" and w+eps < rho < r-eps and abs(z-h) < eps:
            faces.append("lower")
        elif kind == "groove" and w+eps < rho < r-eps and abs(z-t) < eps:
            faces.append("upper")
        else:
            raise Gap("witness outside removable face interior")
    required = {"cap": ["cap"], "boss": ["lid", "wall"],
                "groove": ["lower", "upper", "wall"]}
    if sorted(faces) != required[kind]:
        raise Gap("need the complete feature")
    if kind == "cap":
        return dict(kind="sphere", frame=p["frame"], radius=r)
    return dict(kind="cylinder", frame=p["frame"], radius=r,
                height=h if kind == "boss" else top)


def stock(p):
    kind, r, w, h, t, top = meridian(p)
    f = p["frame"]
    plane = place(f["origin"], [-x for x in f["y"]], f["x"])
    lines = ["partdown 2", 'part "Benchmark" {', f"  sketch plan0 on {plane} {{"]
    if kind == "cap":
        lines.append(f"    r0_0 = path({vec([0,-r])},arc({vec([w,h])},through:{vec([r,0])}),line({vec([0,h])}))")
    else:
        # Overlap the core with each full-width flange in the sketch.
        bands = [(w, 0, top), (r, 0, h)]
        if kind == "groove":
            bands.append((r, t, top))
        for i, band in enumerate(bands):
            width, low, high = (Decimal(str(x)) for x in band)
            lines.append(f"    r0_{i} = rect({width},{high-low},center:[{width/2},{(low+high)/2}])")
        n = len(bands)
        lines.append(f"    r0_{n} = r0_0 + r0_1")
        if n == 3:
            lines.append("    r0_4 = r0_3 + r0_2")
    lines.extend(["  }", "  body0 = revolve(plan0,axis:y,at:0)", "}", ""])
    text = "\n".join(lines)
    validate(text)
    return text


def reduce_edit(p):
    if p.get("action") == "delete_faces" and p.get("op") == "direct":
        try:
            meridian(p["a"])
        except Gap:
            from families.extensions import extend
            return extend(p["a"], p["points"])
        return heal(p["a"], p["points"])
    if p.get("kind") == "slab":
        raise Gap("no evidenced bicubic height grid with knots")
    if p.get("kind") == "sweep":
        raise Gap("placed partial bends require established turn semantics")
    if p.get("kind") == "sweep_path":
        raise Gap("no evidenced spline path transport and twist rule")
    return {k: reduce_edit(v) if k in ("a", "b") and isinstance(v, dict) else v
            for k, v in p.items()}


def render(request):
    if request.get("kind") == "revolve":
        try:
            return stock(request)
        except Gap:
            pass
    from families.extensions import compact
    return compact(reduce_edit(request))
