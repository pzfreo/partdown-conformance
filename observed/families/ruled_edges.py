"""Two corresponding polygon sections for a bilinear slab or drafted angle."""
from math import dist
import re

from families.followup import EPS, require
from families.near_edges import NUMBER
from families.polyhedron import bounds, topology
from translate import num, vec
from worker import source, validate


def boxes(t):
    if t.get("kind") == "box":
        return [t]
    require(t["op"] == "intersection")
    return boxes(t["a"]) + boxes(t["b"])


def arm(t):
    points, edges, faces = topology(bounds(boxes(t)))
    require((len(points), len(edges), len(faces)) == (8, 12, 6))
    height = max(p[2] for p in points.values())
    require(height > EPS)
    for z in (0, height):
        level = [p for p in points.values() if abs(p[2]-z) < EPS]
        require(len(level) == 4)
        x, y, _ = zip(*level)
        for i in (min(x), max(x)):
            for j in (min(y), max(y)):
                require(sum(dist(p, [i,j,z]) < EPS for p in level) == 1)
        yield z, min(x), min(y), max(x), max(y)


def angle_geometry(t):
    sections = []
    segments = []
    for a,b in zip(arm(t["a"]), arm(t["b"])):
        z,x,y,w,v = a
        _,_,_,u,h = b
        require(dist(a[:3], b[:3]) < EPS and x < u < w and y < v < h)
        ring = [[x,y], [w,y], [w,v], [u,v], [u,h], [x,h]]
        sections.append((z, ring))
        vertices = [p+[z] for p in ring]
        segments.extend(zip(vertices, vertices[1:]+vertices[:1]))
    segments.extend(zip(*[[p+[z] for p in ring] for z,ring in sections]))
    return sections, segments


def angle(t, feature):
    sections, segments = angle_geometry(t)
    if feature:
        remaining = list(feature["points"])
        for a,b in segments:
            mid = [(i+j)/2 for i,j in zip(a,b)]
            hits = [p for p in remaining if dist(mid,p) < EPS]
            require(len(hits) == 1)
            remaining.remove(hits[0])
        require(not remaining and feature["act"] == "fillet")
    return loft("xy", sections)


def slab(t, base, feature):
    def upright(body):
        f = body["frame"]
        require([f[k] for k in "xyz"] == [[1,0,0],[0,1,0],[0,0,1]])
        return f["origin"]
    x,y,z = upright(t)
    w,d = t["size"]
    require(z == 0 and w > 0 and d > 0)
    require(t["knots_u"] == t["knots_v"] == [0]*4+[1]*4)
    grid = t["heights"]
    require(len(grid) == 4 and all(len(row) == 4 for row in grid))
    h,l,r = grid[0][0], grid[3][0], grid[3][3]
    require(min(l,r) > 0 and min(l,r) < h < max(l,r))
    for i,row in enumerate(grid):
        for j,value in enumerate(row):
            require(abs(value - ((3-i)*3*h+i*((3-j)*l+j*r))/9) < EPS)
    text = loft("yz", [(level, [[y,0],[y+d,0],[y+d,b],[y,a]])
                       for level,a,b in [(x,h,h),(x+w,l,r)]])
    if base:
        require(base["kind"] == "box")
        width,depth,height = base["size"]
        require(upright(base) == [x-width,y,0] and [depth,height] == [d,h])
        text += (f"  sketch far on yz({num(x-width)}) {{ profile = "
                 f"rect({num(d)},{num(h)},center:{vec([y+d/2,h/2])}) }}\n"
                 f"  base = extrude(far,{num(width)})\n")
    if feature:
        p, = feature["points"]
        require(base and p[0] == x and y < p[1] < y+d and p[2] == h)
    return text


def loft(axis, sections):
    text = 'partdown 2\npart "Ruled sections" {\n'
    for (level,ring),name,label in zip(sections, ("low","high"), "ab"):
        points = ",".join(map(vec, ring))
        text += f"  sketch {name} on {axis}({num(level)}) {{ {label} = polygon([{points}]) }}\n"
    return text + "  wedge = loft([low,high])\n"


def render(req):
    op = req.get("op")
    edit = op in ("chamfer", "fillet")
    stock, f = (req["a"], req["feature"]) if edit else (req, None)
    if stock.get("kind") == "slab":
        text = slab(stock, None, f)
    elif stock.get("op") == "union":
        if stock["b"].get("kind") == "slab":
            text = slab(stock["b"], stock["a"], f)
        else:
            text = angle(stock, f)
    else:
        return source(req)
    if edit:
        require(f["act"] == op and f["size"] > 0)
        target = "wedge" if len(f["points"]) == 18 else "near: "+vec(f["points"][0])
        text += f"  finish = {op}(edges({target}),{num(f['size'])})\n"
    text += "}\n"
    check(text)
    return text


def check(text):
    if "  wedge = " not in text:
        return validate(text)
    n = NUMBER
    pt = rf"\[{n},{n}\]"
    for axis,count in [("xy",6), ("yz",4)]:
        ring = ",".join([pt]*count)
        pattern = 'partdown 2\npart "Ruled sections" {\n'
        for name,label in zip(("low","high"),"ab"):
            pattern += rf"  sketch {name} on {axis}\({n}\) {{ {label} = polygon\(\[{ring}\]\) }}\n"
        pattern += r"  wedge = loft\(\[low,high\]\)\n"
        if axis == "xy":
            pattern += rf"(?:  finish = fillet\(edges\(wedge\),({n})\)\n)?"
        else:
            pattern += (rf"(?:  sketch far on yz\({n}\) {{ profile = rect\({n},{n},center:{pt}\) }}\n"
                        rf"  base = extrude\(far,{n}\)\n"
                        rf"(?:  finish = (?:fillet|chamfer)\(edges\(near: \[{n},{n},{n}\]\),({n})\)\n)?)?")
        match = re.fullmatch(pattern+"}\n", text)
        if match and (match[1] is None or float(match[1]) > 0):
            return
    raise AssertionError("outside two-section grammar")
