"""Revolved tools for groove fillets and unequal cap chamfers, plus sloped rims."""
import re
from math import cos, dist, hypot, pi, sin, sqrt

from families import oval_edges as oval
from families.contacts import append
from families.followup import EPS, add_tool, require
from families.near_edges import NUMBER
from families.pivot import path
from solids import local
from translate import num, place, vec
from rounds import sweep


def rotary_cut(stock, profile, left=False):
    f = stock["frame"]
    plane = place(f["origin"], [-y for y in f["y"]], f["x"])
    if left:
        from families.cap_turns import cap
        text = cap(stock, None)
    else:
        text = oval.render(stock)
    return append(text, plane, profile, "cut({plan},axis:y,at:0)")


def root(error, lo, hi):
    require(error(lo) < 0 < error(hi))
    for _ in range(60):
        mid = (lo + hi)/2
        if error(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi)/2


def bevel(req, left=False, equal=False):
    stock = req["a"]
    if equal:
        flat = chord = req["feature"]["size"]
        edge, = req["feature"]["points"]
    else:
        require(req["action"] == "chamfer_two")
        flat, chord = req["values"]
        edge, face = req["points"]
    region, rims = oval.geometry(stock)
    (a, c), = [(a, c) for a, c in oval.AXES if region == oval.cap(a, c)]
    (radius, base), = rims
    x, y, z = local(stock, edge)
    require(dist((hypot(x, y), z), (radius, base)) < EPS)
    require(0 < flat < radius)
    if not equal:
        x, y, z = local(stock, face)
        require(abs(z-base) < EPS and hypot(x, y) < radius)
    # Euclidean setback from the original rim to the curved face.
    def point(t):
        return a*cos(t), c*sin(t)
    t = root(lambda t: dist(point(t), (radius, base))-chord, pi/6, pi/2)
    u, v = point(t)
    # Extend the chord tool past both contacts to avoid coincident ends.
    p = radius-flat
    dx, dz = u-p, v-base
    require(p-dx > 0 and 0 < u+dx < 2*a and dz > 0)
    corners = [[p-dx, base-dz], [2*a, base-dz], [2*a, v+dz], [u+dx, v+dz]]
    return rotary_cut(stock, "polygon([" + ",".join(map(vec, corners)) + "])", left=left)


def groove(stock, f):
    require(oval.geometry(stock)[0] == oval.GROOVE)
    r = f["size"]
    pt, = f["points"]
    x, y, z = local(stock, pt)
    require(dist((hypot(x, y), z), (6, 4.5)) < EPS and 0 < r < 1.5)
    # Offset the lower ellipse along its outward normal until the
    # rolling centre is one radius inside the cylindrical wall.
    def normal(t):
        a, b = sin(t), 2*cos(t)
        return a/hypot(a, b), b/hypot(a, b)
    t = root(lambda t: 3*sin(t) + r*normal(t)[0] - r, 0, pi/2)
    u, v = normal(t)
    q = [6-3*sin(t), 6-1.5*cos(t)]
    cx, cy = 6-r, q[1]-r*v
    scale = r/hypot(1+u, v)
    mid = [cx+scale*(1+u), cy+scale*v]
    require(0 < cy < 4.5 and dist(q, [cx+r*u, cy+r*v]) < EPS)
    return rotary_cut(stock, path([7, cy], [6, cy], [*q, *mid], [7, q[1]]))


def extrusion(base):
    if "conic" in base["profile"][0][0]:
        cylinder_tool(base)
        return sweep(base, "circle(r:3,center:[0,0])")
    boundary, = base["profile"]
    require(base["kind"] == "extrude" and len(boundary) == 4)
    points = [e["line"][0] for e in boundary]
    require(all(e["line"][1] == q for e, q in zip(boundary, points[1:] + points[:1])))
    shape = "polygon([" + ",".join(map(vec, points)) + "])"
    return sweep(base, shape)


def cylinder_tool(tool):
    loop, = tool["profile"]
    require(tool["kind"] == "extrude" and len(loop) == 4)
    vertices = [(3, 0), (0, 3), (-3, 0), (0, -3)]
    for segment, p, q in zip(loop, vertices, vertices[1:] + vertices[:1]):
        oval.conic(segment, p, [p[0]+q[0], p[1]+q[1]], q, sqrt(0.5))
    return dict(kind="cylinder", frame=tool["frame"], height=tool["height"], radius=3)


def sloped(stock, f):
    require(stock["op"] in ("union", "difference"))
    tool = stock["b"]
    text = add_tool(extrusion(stock["a"]), cylinder_tool(tool), stock["op"] == "difference")
    if f:
        pt, = f["points"]
        x, y, z = local(tool, pt)
        require(abs(hypot(x, y)-3) < EPS and 0 < z < tool["height"])
        text = text[:-2] + f"  finish = fillet(edges(near: {vec(pt)}),{num(f['size'])})\n}}\n"
    return text


def render(req):
    op = req.get("op")
    if req.get("kind") == "extrude":
        text = extrusion(req)
    elif op == "direct":
        text = bevel(req)
    elif op == "fillet":
        stock, f = req["a"], req["feature"]
        require(f["act"] == "fillet" and f["size"] > 0)
        text = groove(stock, f) if stock.get("kind") == "revolve" else sloped(stock, f)
    elif op in ("union", "difference"):
        text = sloped(req, None)
    else:
        text = oval.render(req)
    check(text)
    return text


def check(text, left=False):
    # Only plain four-vertex polygons, as in the ruled-section grammar.
    pt = rf"\[{NUMBER},{NUMBER}\]"
    quad = ",".join([pt]*4)
    text = re.sub(rf"    r[01]_0 = polygon\(\[{quad}\]\)\n", "", text)
    oval.check(text, left=left)
