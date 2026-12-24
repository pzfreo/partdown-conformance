"""Round every edge of a convex intersection by offsetting its inset solid."""

from itertools import combinations
import math
from rewrite import cross
from solids import dot, hollow
from profiles import lines
from translate import Gap


def sub(a, b):
    return [x - y for x, y in zip(a, b)]


def unit(v):
    n = math.hypot(*v)
    if not n:
        raise Gap("zero direction")
    return [x / n for x in v]


def frame(o, z):
    x = unit(
        cross(z, min(([1, 0, 0], [0, 1, 0], [0, 0, 1]), key=lambda a: abs(dot(a, z))))
    )
    return dict(origin=o, x=x, y=cross(z, x), z=z)


def bounds(boxes):
    planes = []
    for box in boxes:
        f = box["frame"]
        for k, w in zip("xyz", box["size"]):
            n = f[k]
            d = dot(n, f["origin"])
            planes.extend([([-x for x in n], -d), (n, d + w)])
    return planes


def topology(planes):
    """Intersect triples of boundary planes, retaining feasible vertices."""
    points = {}
    for triple in combinations(planes, 3):
        normals, distances = zip(*triple)
        cof = [cross(normals[i - 2], normals[i - 1]) for i in range(3)]
        det = dot(normals[0], cof[0])
        if abs(det) < 1e-12:
            continue
        q = [dot(a, distances) / det for a in zip(*cof)]
        slack = [d - dot(n, q) for n, d in planes]
        if min(slack) < -1e-9:
            continue
        key = tuple(i for i, s in enumerate(slack) if abs(s) < 1e-9)
        points.setdefault(key, q)
    if len(points) < 4:
        raise Gap("empty intersection")
    faces = {i: [q for k, q in points.items() if i in k] for i in range(len(planes))}
    faces = {i: vs for i, vs in faces.items() if len(vs) >= 3}
    edges = [
        (a, b)
        for a, b in combinations(points, 2)
        if len(set(a) & set(b) & faces.keys()) == 2
    ]
    if len(points) - len(edges) + len(faces) != 2:
        raise Gap("ambiguous incidence")
    return points, edges, faces


def rounded_intersection(stock, feature):
    boxes = []
    while stock.get("op") == "intersection":
        boxes.append(stock["b"])
        stock = stock["a"]
    boxes.append(stock)
    r = feature["size"]
    if not 2 <= len(boxes) <= 8 or any(b.get("kind") != "box" for b in boxes) or r <= 0:
        raise Gap("need a convex intersection of boxes")
    planes = bounds(boxes)
    original, edges, _ = topology(planes)
    unseen = set(edges)
    for witness in feature["points"]:
        hits = []
        for a, b in unseen:
            v = sub(original[b], original[a])
            w = sub(witness, original[a])
            if 0 < dot(w, v) < dot(v, v) and math.hypot(*cross(w, unit(v))) < 1e-8:
                hits.append((a, b))
        if len(hits) != 1:
            raise Gap("unresolved polyhedron edge")
        unseen.remove(hits[0])
    if unseen:
        raise Gap("need every polyhedron edge")
    points, inner_edges, faces = topology([(n, d - r) for n, d in planes])
    # The inset of a four-plane apex may be a ridge. Use every edge
    # of the new centre solid when adding the radius back.
    body = hollow(boxes[-1], [], r)
    for b in reversed(boxes[:-1]):
        body = dict(op="intersection", a=body, b=hollow(b, [], r))
    for i, vs in faces.items():
        center = [sum(q) / len(vs) for q in zip(*vs)]
        fr = frame(center, planes[i][0])
        uv = [[dot(sub(q, center), fr[k]) for k in "xy"] for q in vs]
        uv.sort(key=lambda p: math.atan2(p[1], p[0]))
        body = dict(
            op="union",
            a=body,
            b=dict(kind="extrude", frame=fr, profile=[lines(uv)], height=r),
        )
    for a, b in inner_edges:
        u, v = points[a], points[b]
        tool = dict(
            kind="cylinder",
            frame=frame(u, unit(sub(v, u))),
            height=math.dist(u, v),
            radius=r,
        )
        body = dict(op="union", a=body, b=tool)
    for q in points.values():
        body = dict(
            op="union",
            a=body,
            b=dict(kind="sphere", frame=frame(q, [0, 0, 1]), radius=r),
        )
    return body
