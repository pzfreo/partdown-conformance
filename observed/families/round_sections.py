"""Compose rounded corner columns from cylinders and equal-axis conic turns."""
import re
from math import dist, sqrt

from families import axial, pivot, placed_rims, quarters, separated
from families.clipped_circles import disk
from families.contacts import append
from families.followup import EPS, require
from families.near_edges import NUMBER
from rounds import sweep
from solids import shifted
from translate import num, place, vec
from worker import append_cut, rules, source, validate


def column(text, p, pos, radius, r, depth, cut=False, top=False):
    x = radius-r
    require(x > 0 and depth > r > 0)
    z = depth-r if top else r
    base = 0 if top else r
    # Add the straight portion, the central flat and the quarter disk.
    for region in (rules.rect(radius, depth-r, -radius/2, base+(depth-r)/2),
                   rules.rect(rules.D(str(x)), r, rules.D(str(-x/2)), depth-r/2 if top else r/2),
                   (disk(r, -x, z), "&", rules.rect(2*r, 2*r, -radius, depth if top else 0))):
        text = pivot.piece(text, p, pos, "x", None, region, cut)
    return text


def rounded(p, feature):
    edges, = p["profile"]
    pt, = feature["points"]
    placed_rims.top_loop(p, edges, pt)
    arcs = [e["arc"] for e in edges if "arc" in e]
    centers = [a["center"] for a in arcs]
    R = arcs[0]["radius"]
    h, r = p["height"], feature["size"]
    require(feature["act"] == "fillet" and h > r > 0 and R > r and
            all(abs(a["radius"]-R) < EPS for a in arcs))
    # The inset polygon is the convex hull of the arc centres.
    # At every level the finished section is its disk dilation.
    text = sweep(p, "polygon([" + ",".join(map(vec, centers)) + "])")
    f = p["frame"]
    k = r/sqrt(2)
    strip = pivot.path([0,0], [R,0], [R,h-r], [R-r,h,R-r+k,h-r+k], [0,h])
    for a,b in zip(centers, centers[1:]+centers[:1]):
        length = dist(a,b)
        require(length > 0)
        u,v = ((y-x)/length for x,y in zip(a,b))
        require(all(u*(y-a[1])-v*(x-a[0]) >= -EPS for x,y in centers))
        # In the plane (outward, up), extrude backwards along the edge.
        outward = [v*x-u*y for x,y in zip(f["x"], f["y"])]
        backwards = [-u*x-v*y for x,y in zip(f["x"], f["y"])]
        plane = place(shifted(p,[*b,0])["frame"]["origin"], backwards, outward)
        text = append(text, plane, strip, "extrude({plan},"+num(length)+")")
    for center in centers:
        text = column(text, p, [*center,0], R, r, h, top=True)
    return text


def check(text):
    n = NUMBER
    pt = rf"\[{n},{n}\]"
    text = re.sub(rf"    r0_0 = polygon\(\[{pt}(?:,{pt}){{2,}}\]\)\n", "", text)
    def equal(match):
        assert float(match[1]) == float(match[2]) > 0
        return ""
    text = re.sub(rf"    r\d+_0 = ellipse\(({n}),({n}),center:{pt}\)\n", equal, text)
    validate(text)


def render(req):
    op = req.get("op")
    if op in ("fillet", "shell"):
        p = req["a"]
        if op == "fillet" and all(e.get("arc", {}).get("sweep", 0) >= 0 for e in p["profile"][0]):
            text = rounded(p, req["feature"])
        else:
            text = pivot.render(req, split=True, corner=column)
    elif req.get("kind") == "extrude":
        text = quarters.render(req)
    elif req.get("kind") == "revolve":
        text = separated.horn(req, disk=disk)
    elif op in ("difference", "union", "intersection"):
        a,b = req["a"], req["b"]
        if b.get("kind") == "revolve":
            text = separated.horn(b, a, op, True, disk=disk)
        elif a.get("kind") == "revolve":
            text = separated.horn(a, b, op, disk=disk)
        elif op == "intersection":
            p,q = (a,b) if a["kind"] == "extrude" else (b,a)
            axial.intersection(p,q)
            inner = p["profile"][1][0]["arc"]["radius"]
            f = p["frame"]
            text = append_cut(sweep(p,disk(q["radius"],0)), place(f["origin"],f["z"],f["x"]),
                          disk(inner,0), p["height"], -p["height"])
        else:
            text = source(req)
    else:
        text = source(req)
    check(text)
    return text
