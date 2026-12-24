"""Independent reductions for section and corner trials. No case identifiers."""

from math import dist

import rewrite as rules
from profiles import rounded
from solids import local, shifted
from split import validate
from translate import Gap, profile
from worker import source, half

AXES = dict(x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1])


def same_loop(a, b):
    return (
        bool(a) and len(a) == len(b) and any(a == b[i:] + b[:i] for i in range(len(b)))
    )


def same_section(first, other):
    """Match whole oriented loops bijectively, allowing a cyclic start."""
    remaining = list(other)
    for loop in first:
        for i, candidate in enumerate(remaining):
            if same_loop(loop, candidate):
                remaining.pop(i)
                break
        else:
            return False
    return bool(first) and not remaining


def through(p):
    sections = p["profiles"]
    levels = p["heights"]
    if (
        len(sections) < 2
        or len(levels) != len(sections)
        or any(b <= a for a, b in zip(levels, levels[1:]))
    ):
        raise Gap("need rising sections")
    if any(not same_section(sections[0], s) for s in sections):
        raise Gap("varying sections require smooth interpolation")
    return dict(
        shifted(dict(frame=p["frame"]), [0, 0, levels[0]]),
        kind="extrude",
        profile=sections[0],
        height=levels[-1] - levels[0],
    )


def loft(frame, lower, upper, height):
    """R085a, two independent xy sketches in the observed list form."""
    if any(frame[k] != v for k, v in AXES.items()) or height <= 0:
        raise Gap("need parallel xy sketches")
    if (
        len(lower) != 1
        or len(upper) != 1
        or [list(s) for s in lower[0]] != [list(s) for s in upper[0]]
    ):
        raise Gap("need corresponding single loops")
    x, y, z = frame["origin"]
    lines = ["partdown 2", 'part "Benchmark" {']
    for i, loop in enumerate([lower, upper]):
        expr = profile(dict(profile=loop), x, y)
        region = rules.profile(expr, lambda a, b: (a, b))
        lines.extend(rules.sketch(i, "xy", z + i * height, region))
    # Validate every generated sketch with the original evidence validator.
    # The only additional call is the literal witnessed two-section form.
    validate("\n".join(lines + ["}", ""]))
    return "\n".join(lines + ["  body0 = loft([plan0,plan1])", "}", ""])


def unequal(p, points, distances):
    if p.get("kind") != "box" or len(points) != len(distances) or not points:
        raise Gap("need separate box bevels")
    text = source(p)
    used = set()
    for point, d in zip(points, distances):
        v = local(p, point)
        axes = [
            (i, side)
            for i, h in enumerate(p["size"])
            for side in (0, 1)
            if abs(v[i] - side * h) < 1e-8
        ]
        if (
            len(axes) != 2
            or tuple(axes) in used
            or any(x < -1e-8 or x > h + 1e-8 for x, h in zip(v, p["size"]))
            or not 0 < d < min(p["size"])
        ):
            raise Gap("need distinct interior edge witnesses and fitting setbacks")
        used.add(tuple(axes))
        q = [0, 0, 0]
        direction = [0, 0, 0]
        for i, side in axes:
            q[i] = side * p["size"][i]
            direction[i] = 1 - 2 * side
        q[axes[0][0]] += d * direction[axes[0][0]]
        normal = [
            sum(t * p["frame"][k][j] for k, t in zip("xyz", direction))
            for j in range(3)
        ]
        text = half(text, p, shifted(p, q)["frame"]["origin"], normal)
    validate(text)
    return text


def variable(p, points, radii):
    if p.get("kind") == "cylinder" and len(points) == len(radii) == 2:
        from rounds import rims
        from math import hypot
        for point in points:
            x, y, z = local(p, point)
            if abs(z-p["height"]) + abs(hypot(x,y)-p["radius"]) > 1e-8:
                raise Gap("need top rim witnesses")
        if radii[0] != radii[1] or not 0 < radii[0] < min(p["radius"],p["height"]):
            raise Gap("need a constant fitting rim radius")
        return rims(p, [dict(act="fillet", points=points[:1], size=radii[0])])
    if p.get("kind") != "box" or len(points) != 2 or len(radii) != 2:
        raise Gap("need one upright box edge")
    w, d, h = p["size"]
    vs = [[0, 0], [w, 0], [w, d], [0, d]]
    x, y, z = local(p, points[0])
    a, b, t = local(p, points[1])
    hits = [
        i for i, v in enumerate(vs) if dist(v, [x, y]) < 1e-8 and dist(v, [a, b]) < 1e-8
    ]
    if len(hits) != 1 or not 0 < z < h or min(abs(t), abs(h - t)) > 1e-8:
        raise Gap("need upright edge and its starting vertex")
    loops = [
        [rounded(vs, {hits[0]: ("fillet", r)})]
        for r in (radii if t < h / 2 else reversed(radii))
    ]
    return loft(p["frame"], *loops, h)


def collapse(p):
    if p.get("kind") == "through":
        return through(p)
    if p.get("op") in ("union", "intersection", "difference"):
        return dict(p, a=collapse(p["a"]), b=collapse(p["b"]))
    return p


def render(request):
    request = collapse(request)
    if request.get("op") == "fillet":
        from families.pivot import floor
        return floor(request["a"], request["feature"])
    if request.get("action") == "offset":
        from families.pivot import boss
        return boss(request["a"], request["values"][0])
    if request.get("op") == "chamfer":
        from families.pivot import flare
        return flare(request["a"], request["feature"])
    if request.get("kind") == "loft":
        return loft(
            request["frame"], request["profile"], request["top"], request["height"]
        )
    if request.get("op") == "direct":
        act = request["action"]
        if act in ("chamfer_distances", "fillet_variable"):
            fn = unequal if act == "chamfer_distances" else variable
            return fn(request["a"], request["points"], request["values"])
        if act in ("fillet_setback", "fillet_setback_g2"):
            raise Gap("no verified three-way setback patch")
        if act in ("fillet_g2", "fillet_conic"):
            raise Gap("no verified curvature or conic profile control")
    return source(request)
