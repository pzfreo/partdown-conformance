"""Left half profiles and an internally tangent spheroidal cap rim tool."""
from math import cos, dist, hypot, pi, sin

from families import oval_edges as oval, spheroids
from families.contacts import append
from families.followup import EPS, require
from families.meridian_cuts import root
from families.pivot import path
from rounds import sweep
from solids import local
from translate import place


def cap(stock, feature):
    region, rims = oval.geometry(stock)
    (a, c), = [(a, c) for a, c in oval.AXES if region == oval.cap(a, c)]
    if a != c:
        region = oval.cap(a, c, left=True)
    text = sweep(stock, region, True)
    if feature is None:
        return text
    (radius, base), = rims
    pt, = feature["points"]
    x, y, z = local(stock, pt)
    r = feature["size"]
    require(feature["act"] == "fillet" and dist((hypot(x,y), z), (radius, base)) < EPS)
    # Below the minimum meridian curvature radius the inward parallel
    # has strictly increasing height on the open quadrant.
    require(0 < r < min(c/4, a*a/c, c*c/a))
    cy = base+r

    def normal(t):
        x, y = c*cos(t), a*sin(t)
        return x/hypot(x,y), y/hypot(x,y)

    t = root(lambda t: c*sin(t)-r*normal(t)[1]-cy, pi/6, pi/2)
    u, v = normal(t)
    q = [a*cos(t), c*sin(t)]
    cx = q[0]-r*u
    require(0 < cx < radius and abs(cy+r*v-q[1]) < EPS)
    # The arc bisector is the normalised sum of (0,-1) and (u,v).
    scale = r/hypot(u, v-1)
    mid = [cx+scale*u, cy+scale*(v-1)]
    shape = path([cx, 0], [cx, base], [*q, *mid], [2*a, q[1]], [2*a, 0])
    f = stock["frame"]
    plane = place(f["origin"], [-y for y in f["y"]], f["x"])
    return append(text, plane, shape, "cut({plan},axis:y,at:0)")


def check(text):
    if "ellipse(" in text and "center:[0,0])" in text and any(
            f"    r0_1 = {oval.cap(a,c,left=True)[2]}\n" in text
            for a,c in oval.AXES if a != c):
        oval.check(text, left=True)
    elif "ellipse(" in text:
        spheroids.check(text, left=True)
    else:
        oval.check(text)


def render(req):
    if req.get("op") == "fillet":
        text = cap(req["a"], req["feature"])
    elif req.get("kind") == "revolve" and "line" in req["profile"][0][0]:
        text = cap(req, None)
    else:
        text = spheroids.render(req, left=True)
    check(text)
    return text
