"""Frozen pilot for box contacts, stopped edge blends and affine boxes."""

from math import hypot, sqrt

from worker import Gap, half, place, rules, source, validate
from translate import num, vec
from solids import dot, local, shifted
from families.extensions import compact

EPS = 1e-8
AXES = dict(x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1])


def affine(p, matrix):
    """Map each independent slab of the source box to a pair of parallel planes."""
    if p.get("kind") != "box":
        raise Gap("need planar box")
    f = p["frame"]
    origin = [dot(row[:3], f["origin"]) + row[3] for row in matrix]
    spans = [[dot(row[:3], f[k])*size for row in matrix]
             for k, size in zip("xyz", p["size"])]
    center = [a + sum(side)/2 for a, side in zip(origin, zip(*spans))]
    radius = sum(hypot(*v) for v in spans)
    block = dict(kind="box", size=[2*radius]*3,
                 frame=dict(AXES, origin=[x-radius for x in center]))
    text = source(block)
    for i, v in enumerate(spans):
        n = rules.cross(spans[i-2], spans[i-1])
        if dot(n, v) == 0:
            raise Gap("singular affine map")
        if dot(n, v) < 0:
            n = [-x for x in n]
        text = half(text, block, origin, n)
        text = half(text, block, [a+b for a, b in zip(origin, v)], [-x for x in n])
    return text


def append(text, plane, region, call):
    i = text.count("  sketch ")
    lines = rules.sketch(i, "xy", 0, region)
    lines[0] = lines[0].replace("xy(0)", plane)
    lines.append(f"  body{i} = " + call.format(plan=f"plan{i}"))
    return "\n".join(text.splitlines()[:-1] + lines + ["}", ""])


def section(text, p, origin, axes, signs, length, region, add=False):
    # Directions in the section point from the edge into the affected quadrant.
    f = p["frame"]
    x, y = [[s*a for a in f["xyz"[i]]] for i, s in zip(axes, signs)]
    z = rules.cross(x, y)
    k = 3-sum(axes)
    q = list(origin)
    if dot(z, f["xyz"[k]]) < 0:
        q[k] += length
    plane = place(shifted(p, q)["frame"]["origin"], z, x)
    h = num(length)
    op = "extrude({plan}," + h + ")" if add else "cut({plan},from:-" + h + ",depth:" + h + ")"
    return append(text, plane, region, op)


def corner(r, reach=None):
    # From (run,0) to (0,reach) on a circle centred at (run,r).
    reach = r if reach is None else min(r, reach)
    if not 0 < reach <= r:
        raise Gap("need positive reach")
    run = sqrt(reach*(2*r-reach))
    scale = r/hypot(run, 2*r-reach)
    mid = [run*(1-scale), r-(2*r-reach)*scale]
    return f"path([0,0],line({vec([run,0])}),arc({vec([0,reach])},through:{vec(mid)}))"


def elbow(p, feature):
    path = p["profile"][0]
    if len(path) != 6 or any("line" not in e for e in path):
        raise Gap("need six straight sides")
    w, d = path[1]["line"][1]
    h = p["height"]
    u, v = path[4]["line"][0]
    vs = [[0, 0], [w, 0], [w, d], [u, d], [u, v], [0, v]]
    r = feature["size"]
    if (len(p["profile"]) != 1 or [e["line"] for e in path] !=
            [[a, b] for a, b in zip(vs, vs[1:]+vs[:1])]
            or not (0 < u < w and d < v and 0 < r < min(d, h))
            or len(feature["points"]) != 1):
        raise Gap("need one L-prism edge")
    x, y, z = local(p, feature["points"][0])
    if not (u < x < w and abs(y-d) < EPS and abs(z-h) < EPS):
        raise Gap("need upper edge ending at inside corner")
    region = corner(r)
    if feature["act"] == "chamfer":
        # A rotated cutting rectangle reaches beyond both free faces.
        f = p["frame"]
        axis = [(a-b)/sqrt(2) for a, b in zip(f["y"], f["z"])]
        plane = place(shifted(p, [u, d-r, h])["frame"]["origin"], f["x"], axis)
        return append(compact(p), plane, rules.rect(4*r, 2*r, 0, r),
                      "cut({plan},from:-"+num(w-u)+",depth:"+num(w-u)+")")
    return section(compact(p), p, [u, d, h], (1, 2), (-1, -1), w-u, region)


def crease(p, features):
    w, d, h = p["size"]
    r = features[0]["size"]
    points = [local(p, pt) for pt in features[0]["points"]]
    if (not 0 < 2*r < min(w, d, h) or len(points) != 2
            or not all(abs(q[2]-h) < EPS for q in points)
            or not any(abs(x) < EPS and 0 < y < d for x, y, z in points)
            or not any(abs(y) < EPS and 0 < x < w for x, y, z in points)):
        raise Gap("need two top edges meeting above local origin")
    text = section(source(p), p, [0, 0, h], (1, 2), (1, -1), w, corner(r))
    text = section(text, p, [0, 0, h], (0, 2), (1, -1), d, corner(r))
    if len(features) == 1:
        return text
    last = features[1]
    if len(last["points"]) != 1 or last["size"] != r:
        raise Gap("unequal radii need a moving centre along the crease")
    x, y, z = local(p, last["points"][0])
    if hypot(x, y) >= EPS or not 0 < z < h-r:
        raise Gap("need upright below the crease")
    text = section(text, p, [0, 0, 0], (0, 1), (1, 1), h, corner(r))
    # Above the upright and inside both setbacks the centre is stationary.
    text = section(text, p, [0, 0, h-r], (0, 1), (1, 1), r,
                   rules.rect(r, r, r/2, r/2))
    center = shifted(p, [r, r, h-r])["frame"]["origin"]
    plane = place(center, p["frame"]["z"], p["frame"]["x"])
    return append(text, plane, rules.arc([0, -r], [0, r], [r, 0]),
                  "revolve({plan},axis:y,at:0)")


def joined(p, features):
    a, b = p["a"], p["b"]
    if (a.get("kind") != "box" or b.get("kind") != "box"
            or any(a["frame"][k] != b["frame"][k] for k in "xyz")):
        raise Gap("need parallel boxes")
    w, d, h = a["size"]
    x, y, z = local(a, b["frame"]["origin"])
    u, v, g = b["size"]
    end, back = x+u, y+v
    if abs(z-h) > EPS:
        raise Gap("need stacked boxes")
    text = source(p)
    used = {}
    for f in features:
        r = f["size"]
        if not f["points"] or not 0 < r < min(h, w, d, u, v):
            raise Gap("radius outside stock")
        for pt in f["points"]:
            i, j, k = local(a, pt)
            if (abs(x) < EPS and end+r < w and 0 < y < j < back < d
                    and abs(i-end) < EPS and abs(k-h-g) < EPS):
                if len(features) != 1 or len(f["points"]) != 1:
                    raise Gap("need a single upper edge")
                return section(text, a, [end, y, h+g], (0, 2), (-1, -1),
                               v, corner(r, g))
            if abs(k-h) > EPS:
                raise Gap("need contact-plane edge")
            if x < 0 < w < end and y < 0 < d < back and 0 < i < w:
                if len(f["points"]) != 1 or r >= g:
                    raise Gap("need a separate eave or rim")
                root = abs(j) < EPS
                if (not root and abs(j-y) >= EPS) or root in used or sum(used.values())+r >= -y:
                    raise Gap("interacting eave and rim")
                used[root] = r
                if root:
                    text = section(text, a, [0, 0, h], (1, 2), (-1, -1), w, corner(r), True)
                else:
                    text = section(text, a, [x, y, h], (1, 2), (1, 1), u, corner(r))
                continue
            if not (0 < x < w < end and 0 < y < back < d and r < min(g, w-x, end-w, y, d-back)):
                raise Gap("need isolated saddle")
            if abs(i-w) < EPS and 0 < j < d:
                if j < y or j > back:
                    lo, hi = (0, y) if j < y else (back, d)
                    text = section(text, a, [w, lo, h], (0, 2), (-1, -1), hi-lo, corner(r))
                else:
                    text = section(text, a, [w, y, h], (0, 2), (1, -1), v, corner(r), True)
            elif min(abs(j-y), abs(j-back)) < EPS and x < i < end:
                side, s = (y, 1) if abs(j-y) < EPS else (back, -1)
                if i > w:
                    text = section(text, a, [w, side, h], (1, 2), (s, 1), end-w, corner(r))
                else:
                    text = section(text, a, [x, side, h], (1, 2), (-s, 1), w-x, corner(r), True)
            else:
                raise Gap("point outside supported saddle edges")
    return text


def render(request):
    op = request.get("op")
    if op == "direct" and request["action"] == "affine":
        values = request["values"]
        text = affine(request["a"], [values[i:i+4] for i in range(0, 12, 4)])
    elif op == "transform" and request["a"].get("kind") == "box":
        text = affine(request["a"], request["matrix"])
    elif op in ("fillet", "chamfer"):
        p = request["a"]
        features = [request["feature"]]
        if p.get("op") == "fillet":
            features.insert(0, p["feature"])
            p = p["a"]
        if any(f["act"] != "fillet" for f in features) and (
                len(features) != 1 or p.get("kind") != "extrude"):
            raise Gap("only the stopped L edge supports chamfer here")
        if p.get("kind") == "extrude":
            if len(features) != 1:
                raise Gap("need one stopped treatment")
            text = elbow(p, features[0])
        elif p.get("kind") == "box":
            text = crease(p, features)
        elif p.get("op") == "union":
            text = joined(p, features)
        else:
            raise Gap("unsupported contact")
    else:
        text = compact(request)
    validate(text)
    return text
