"""Sew loose planar STEP rings by fitting a common right prism."""
from itertools import combinations
from math import dist, hypot, isfinite
import re

from families.followup import require
from solids import dot
from families.contacts import append
from families.pivot import path
from families.near_edges import NUMBER
from translate import Gap, num, place
from worker import rules, validate


def sub(a, b):
    return [x-y for x, y in zip(a, b, strict=True)]


def unit(v):
    length = hypot(*v)
    require(length > 1e-10)
    return [x/length for x in v]


def cycles(ring):
    for seq in (ring, ring[::-1]):
        for j in range(len(seq)):
            yield seq[j:]+seq[:j]


def rings(text):
    """Restricted AP214 surface model. Follow the actual oriented loops."""
    require("SI_UNIT(.MILLI.,.METRE.)" in text)
    entities = {}
    for key, kind, args in re.findall(r"^#(\d+)=(\w+)\((.*)\);$", text, re.M):
        require(key not in entities)
        entities[key] = kind, args

    def refs(key, kind):
        actual, args = entities[key]
        require(actual == kind)
        if kind in ("EDGE_CURVE", "ORIENTED_EDGE", "FACE_OUTER_BOUND", "ADVANCED_FACE"):
            require(args.endswith(",.T."))
        return re.findall(r"#(\d+)", args)

    def point(key, kind):
        actual, args = entities[key]
        require(actual == kind and args.startswith("'',(") and args.endswith(")"))
        p = list(map(float, args[4:-1].split(",")))
        require(len(p) == 3 and all(map(isfinite, p)))
        return p

    model, = [k for k, (kind, _) in entities.items() if kind == "SHELL_BASED_SURFACE_MODEL"]
    shells = refs(model, "SHELL_BASED_SURFACE_MODEL")
    require(5 <= len(shells) <= 64 and len(set(shells)) == len(shells))
    faces = []
    for shell in shells:
        face, = refs(shell, "OPEN_SHELL")
        bound, plane = refs(face, "ADVANCED_FACE")
        frame, = refs(plane, "PLANE")
        origin, axis, _ = refs(frame, "AXIS2_PLACEMENT_3D")
        normal = unit(point(axis, "DIRECTION"))
        base = point(origin, "CARTESIAN_POINT")
        loop, = refs(bound, "FACE_OUTER_BOUND")
        edges = []
        vertices = []
        for oe in refs(loop, "EDGE_LOOP"):
            edge, = refs(oe, "ORIENTED_EDGE")
            a, b, curve = refs(edge, "EDGE_CURVE")
            anchor, vector = refs(curve, "LINE")
            direction, = refs(vector, "VECTOR")
            v = unit(point(direction, "DIRECTION"))
            for vertex in (a, b):
                k, = refs(vertex, "VERTEX_POINT")
                p = point(k, "CARTESIAN_POINT")
                require(abs(dot(sub(p, base), normal)) < 1e-9)
                require(hypot(*rules.cross(sub(p, point(anchor, "CARTESIAN_POINT")), v)) < 1e-9)
                if vertex == a:
                    vertices.append(p)
            edges.append((a, b))
        require(3 <= len(edges) <= len(shells)-1)
        require([b for a,b in edges] == [a for a,b in edges[1:]+edges[:1]])
        faces.append(vertices)
    return faces


def fit(faces, tol):
    n = len(faces)-2
    for i, j in combinations(range(len(faces)), 2):
        a, b = faces[i], faces[j]
        sides = [s for k,s in enumerate(faces) if k not in (i,j)]
        if len(a) != n or len(b) != n or any(len(s) != 4 for s in sides):
            continue
        x = unit(sub(a[1], a[0]))
        z = unit(rules.cross(x, sub(a[2], a[0])))
        y = rules.cross(z, x)
        if dot(sub(b[0], a[0]), z) < 0:
            z, y = sub([0]*3, z), sub([0]*3, y)
        # Moving a side along its normal leaves both axial coordinates intact.
        levels = [dot(sub(p, a[0]), z) for s in sides for p in s]
        low, high = min(levels), max(levels)
        if high-low <= 2*tol or abs(low) > tol:
            continue
        origin = [p+low*d for p,d in zip(a[0], z)]
        xy = [[dot(sub(p, origin), v) for v in (x, y)] for p in a]

        def layer(h):
            return [[o+u*r+v*t+h*w for o,r,t,w in zip(origin,x,y,z)] for u,v in xy]

        def matches(ring, target):
            return any(all(dist(p,q) <= tol for p,q in zip(seq, target, strict=True))
                       for seq in cycles(ring))

        bottom, top = layer(0), layer(high-low)
        if not matches(a, bottom) or not matches(b, top):
            continue
        for k in range(n):
            wall = [bottom[k-1], bottom[k], top[k], top[k-1]]
            hits = [idx for idx,s in enumerate(sides) if matches(s, wall)]
            if len(hits) != 1:
                break
            sides.pop(hits[0])
        else:
            return place(origin, z, x), path(*xy), num(high-low)
    raise Gap("loose faces do not bound a right prism within tolerance")


def render(req):
    require(req.get("op") == "read" and 0 < req.get("sew", 0) < 1)
    try:
        support, outline, height = fit(rings(req["text"]), req["sew"])
    except (KeyError, ValueError, IndexError) as exc:
        raise Gap("unsupported loose face data") from exc
    text = append('partdown 2\npart "Sewn prism" {\n}\n', support, outline,
                  "extrude({plan},"+height+")")
    check(text)
    return text


def check(text):
    point = rf"\[{NUMBER},{NUMBER}\]"
    profile = rf"path\({point}(?:,line\({point}\)){{2,}}\)"
    match, = re.findall(profile, text)
    assert text.count("path(") == text.count("extrude(") == 1
    # Validate the line list above and use the common frame and action audit.
    validate(text.replace(match, "rect(1,1,center:[0,0])"))
