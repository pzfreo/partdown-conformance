"""Construct circular rim finishes in an axial sketch and straight bevels in plan."""

import math
from decimal import Decimal as D

import rewrite as rules
from solids import local
from translate import Gap, place


def sweep(p, region, rotary=False):
    f = p["frame"]
    normal = [-y for y in f["y"]] if rotary else f["z"]
    support = place(f["origin"], normal, f["x"])
    lines = rules.sketch(0, "xy", 0, region)
    lines[0] = lines[0].replace("xy(0)", support)
    call = (
        "revolve(plan0,axis:y,at:0)"
        if rotary
        else f"extrude(plan0,{rules.num(D(str(p['height'])))})"
    )
    return "\n".join(
        ["partdown 2", 'part "Benchmark" {', *lines, f"  body0 = {call}", "}", ""]
    )


def rims(stock, features):
    # In the plane through the axis a circular edge is one profile vertex.
    # Both chamfer setbacks are measured along the adjacent section lines.
    h = stock["height"]
    a, b = (
        (stock["radius"],) * 2
        if stock["kind"] == "cylinder"
        else (stock["bottom"], stock["top"])
    )
    ends = {}
    for feature in features:
        if not feature["points"] or feature["size"] <= 0:
            raise Gap("invalid rim finish")
        for pt in feature["points"]:
            x, y, z = local(stock, pt)
            hits = [
                i
                for i, r in enumerate((a, b))
                if r > 0 and math.hypot(math.hypot(x, y) - r, z - i * h) < 1e-8
            ]
            if len(hits) != 1 or hits[0] in ends:
                raise Gap("need distinct circular rims")
            ends[hits[0]] = feature
    a, b, h = map(lambda x: D(str(x)), (a, b, h))
    length = ((b - a) ** 2 + h * h).sqrt()
    points = [(D(0), D(0))]
    radii = [0]
    setbacks = []
    for i, rad in enumerate((a, b)):
        if not rad:
            continue
        z = h * i
        dr = (b - a) * (1 - 2 * i) / length
        dz = h * (1 - 2 * i) / length
        if i not in ends:
            points.append((rad, z))
            radii.append(0)
            continue
        feature = ends[i]
        r = D(str(feature["size"]))
        fillet = feature["act"] == "fillet"
        d = r * ((1 - dr) / (1 + dr)).sqrt() if fillet else r
        if d >= rad:
            raise Gap("finish reaches axis")
        setbacks.append(d)
        if fillet:
            points.append((rad, z))
            radii.append(r)
        else:
            pair = [(rad - d, z), (rad + dr * d, z + dz * d)]
            points.extend(pair[::-1] if i else pair)
            radii.extend([0, 0])
    if sum(setbacks) >= length:
        raise Gap("meeting rim finishes")
    points.append((D(0), h))
    radii.append(0)
    return sweep(stock, rules.convex(points, radii if any(radii) else None), True)


def bevel_points(stock, points, distances):
    # The first witness locates the upright edge, the second disambiguates
    # the side on which Springcraft specifies its first setback.
    if stock.get("kind") != "extrude" or len(stock["profile"]) != 1:
        raise Gap("need one straight-sided prism")
    loop = stock["profile"][0]
    if not all("line" in s for s in loop):
        raise Gap("curved bevel section")
    vertices = [s["line"][0] for s in loop]
    (x, y, z), (u, v, w) = [local(stock, pt) for pt in points]
    if not (0 < z < stock["height"] and 0 < w < stock["height"] and min(distances) > 0):
        raise Gap("need upright edge and side")
    ids = [i for i, p in enumerate(vertices) if math.dist(p, (x, y)) < 1e-8]
    if len(ids) != 1:
        raise Gap("edge outside footprint")
    i = ids[0]
    p = vertices[i]
    pair = []
    selected = 0
    for q in [vertices[i - 1], vertices[(i + 1) % len(vertices)]]:
        length = math.dist(p, q)
        if not length:
            raise Gap("degenerate edge")
        dx, dy = [(b - a) / length for a, b in zip(p, q)]
        first = (
            abs((u - p[0]) * dy - (v - p[1]) * dx) < 1e-8
            and 0 < (u - p[0]) * dx + (v - p[1]) * dy < length
        )
        selected += int(first)
        d = distances[0 if first else 1]
        if d >= length:
            raise Gap("bevel exceeds available edge")
        pair.append([p[0] + dx * d, p[1] + dy * d])
    if selected != 1:
        raise Gap("need one incident face")
    return vertices,i,pair


def bevel(stock, points, distances):
    vertices,i,pair = bevel_points(stock,points,distances)
    vertices[i : i + 1] = pair
    return sweep(stock, rules.outline([tuple(D(str(t)) for t in v) for v in vertices]))
