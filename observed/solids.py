"""Exact reductions of primitive edits to ordinary sketches and sweeps."""

import math

from translate import Gap


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def shifted(p, delta):
    f = p["frame"]
    o = [
        a + sum(d * f[k][i] for k, d in zip("xyz", delta, strict=True))
        for i, a in enumerate(f["origin"])
    ]
    return dict(p, frame=dict(f, origin=o))


def local(p, pt):
    f = p["frame"]
    v = [x - y for x, y in zip(pt, f["origin"], strict=True)]
    return [dot(v, f[k]) for k in "xyz"]


def box_faces(p, points):
    faces = set()
    for pt in points:
        q = local(p, pt)
        hits = [
            (i, side)
            for i, h in enumerate(p["size"])
            for side in (0, 1)
            if abs(q[i] - side * h) < 1e-8
        ]
        if len(hits) != 1 or any(
            not -1e-8 <= x <= h + 1e-8 for x, h in zip(q, p["size"], strict=True)
        ):
            raise Gap("need a point inside one box face")
        faces.add(hits[0])
    return faces


def resize(p, offsets):
    # Signed outward displacements indexed by local axis and end.
    low = [-offsets.get((i, 0), 0) for i in range(3)]
    size = [v + offsets.get((i, 1), 0) - low[i] for i, v in enumerate(p["size"])]
    if min(size) <= 0:
        raise Gap("collapsed box")
    return dict(shifted(p, low), size=size)


def hollow(p, openings, t):
    if t <= 0:
        raise Gap("nonpositive wall")
    k = p.get("kind")
    if k == "box":
        open_faces = box_faces(p, openings)
        return resize(
            p,
            {(i, j): -t for i in range(3) for j in (0, 1) if (i, j) not in open_faces},
        )
    if k == "sphere" and not openings and p["radius"] > t:
        return dict(p, radius=p["radius"] - t)
    if k not in ("cone", "cylinder"):
        raise Gap("need a primitive for the cavity")
    h = p["height"]
    a, b = (p["radius"],) * 2 if k == "cylinder" else (p["bottom"], p["top"])
    ends = set()
    for pt in openings:
        x, y, z = local(p, pt)
        hits = [
            i
            for i, r in enumerate((a, b))
            if abs(z - i * h) < 1e-8 and math.hypot(x, y) < r
        ]
        if len(hits) != 1:
            raise Gap("shell opening outside cap")
        ends.add(hits[0])
    lo = 0 if 0 in ends else t
    hi = h if 1 in ends else h - t
    slope = (b - a) / h
    r = a - t * math.hypot(1, slope)
    # Where the inward parallel line reaches the axis the cavity ends.
    if slope > 0:
        lo = max(lo, -r / slope)
    elif slope < 0:
        hi = min(hi, -r / slope)
    if hi <= lo or (not slope and r <= 0):
        raise Gap("collapsed cavity")
    q = dict(shifted(p, [0, 0, lo]), height=hi - lo)
    if k == "cylinder":
        return dict(q, radius=r)
    return dict(q, bottom=max(0, r + lo * slope), top=max(0, r + hi * slope))


def edit(request):
    p = request["a"]
    k = p.get("kind")
    action = request["action"]
    pts = request["points"]
    v = request["values"]
    if action == "offset" and v[0] > 0:
        t = v[0]
        if k == "sphere":
            return dict(p, radius=p["radius"] + t)
        if k == "torus" and p["minor"] + t < p["major"]:
            return dict(p, minor=p["minor"] + t)
        if k == "box":
            # Sweep the rounded expanded footprint, then roll its two rims.
            q = resize(p, {(i, j): t for i in range(3) for j in (0, 1)})
            if any(
                q["frame"][axis] != basis
                for axis, basis in zip("xyz", [[1, 0, 0], [0, 1, 0], [0, 0, 1]])
            ):
                raise Gap("offset needs upright box")
            w, d, h = q["size"]
            points = [
                [x, y, z] for x, y in [(0, 0), (w, 0), (w, d), (0, d)] for z in (h / 2,)
            ]
            for z in (0, h):
                points.extend(
                    [[w / 2, 0, z], [w, d / 2, z], [w / 2, d, z], [0, d / 2, z]]
                )
            o = q["frame"]["origin"]
            world = [[a + b for a, b in zip(pt, o)] for pt in points]
            return dict(
                op="fillet", a=q, feature=dict(act="fillet", size=t, points=world)
            )
    if k == "box" and action in ("offset_faces", "move_faces"):
        faces = box_faces(p, pts)
        if action == "offset_faces":
            return resize(p, {face: v[0] for face in faces})
        if [x for i, x in enumerate(v) if i % 4 != 3] != [1, 0, 0, 0, 1, 0, 0, 0, 1]:
            raise Gap("need pure translation")
        return resize(
            p,
            {
                (i, j): (2 * j - 1) * dot(p["frame"]["xyz"[i]], v[3::4])
                for i, j in faces
            },
        )
    if k == "cylinder" and action == "offset_faces":
        r, h = p["radius"], p["height"]
        sides = set()
        for pt in pts:
            x, y, z = local(p, pt)
            if abs(math.hypot(x, y) - r) < 1e-8 and 0 < z < h:
                sides.add("rim")
            elif math.hypot(x, y) < r and min(abs(z), abs(z - h)) < 1e-8:
                sides.add("top" if z > h / 2 else "base")
            else:
                raise Gap("ambiguous cylinder face")
        dz = -v[0] if "base" in sides else 0
        height = h - dz + (v[0] if "top" in sides else 0)
        radius = r + (v[0] if "rim" in sides else 0)
        if min(radius, height) > 0:
            return dict(shifted(p, [0, 0, dz]), radius=radius, height=height)
    raise Gap("unsupported primitive edit " + action)


def draft_planes(stock, points, values):
    if stock.get("kind") != "box":
        raise Gap("draft needs box")
    frame = stock["frame"]
    pull = values[3:6]
    angle = values[6]
    if (
        math.dist(pull, frame["z"]) > 1e-12
        or abs(local(stock, values[:3])[2]) > 1e-12
        or not 0 < angle < math.pi / 2
    ):
        raise Gap("draft needs positive taper from base")
    for i, side in sorted(box_faces(stock, points)):
        if i == 2:
            raise Gap("draft needs side face")
        delta = [0, 0, 0]
        delta[i] = side * stock["size"][i]
        origin = shifted(stock, delta)["frame"]["origin"]
        inward = [
            (1 - 2 * side) * math.cos(angle) * a - math.sin(angle) * b
            for a, b in zip(frame["xyz"[i]], pull)
        ]
        yield origin, inward


def box_walls(outer, inner):
    """Partition a hollow box tool into disjoint slabs in the outer frame."""
    if outer.get("kind") != "box" or inner.get("kind") != "box":
        raise Gap("need two box operands")
    if any(outer["frame"][k] != inner["frame"][k] for k in "xyz"):
        raise Gap("need aligned box axes")
    base = local(outer, inner["frame"]["origin"])
    lo = [0.0, 0.0, 0.0]
    hi = list(outer["size"])
    for i, (x, h) in enumerate(zip(base, inner["size"], strict=True)):
        if not 0 < x < x + h < hi[i]:
            raise Gap("need a fully enclosed void")
        for start, end in [(0, x), (x + h, hi[i])]:
            pos = lo.copy()
            pos[i] = start
            size = [b - a for a, b in zip(lo, hi)]
            size[i] = end - start
            yield dict(shifted(outer, pos), size=size)
        lo[i] = x
        hi[i] = x + h
