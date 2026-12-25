"""Reuse rotated stock and remove artificial cap contacts for parallel prisms."""
from math import dist, hypot
from families import projected, projected_edges
from families.followup import require
from families.imported import filename
from solids import local, shifted
from translate import place
from worker import Program


def bound(p):
    controls = p["profile"][0][0]["spline"]["ctrl"]
    return 1 + dist(p["frame"]["origin"], [0]*3) + p["height"] + max(hypot(*q) for q in controls)


def attachment(f):
    return place(local(dict(frame=f), [0]*3), [f[k][2] for k in "xyz"], [f[k][0] for k in "xyz"])


def rotated(a, b):
    """Recover the rotation from the first nonzero radius and check all poles."""
    p, q = [s["profile"][0][0]["spline"] for s in (a, b)]
    require(p["knots"] == q["knots"] and p["degree"] == q["degree"] == 3)
    require(abs(a["height"]-b["height"]) < 1e-12)
    (x, y), (u, v) = p["ctrl"][0], q["ctrl"][0]
    delta = [u-x, v-y, 0]
    if all(dist((i+delta[0], j+delta[1]), target) < 1e-12
           for (i,j), target in zip(p["ctrl"], q["ctrl"], strict=True)):
        return shifted(b, delta)["frame"]
    d = hypot(x, y)*hypot(u, v)
    require(d > 0)
    c, s = (x*u+y*v)/d, (x*v-y*u)/d
    for (x, y), target in zip(p["ctrl"], q["ctrl"], strict=True):
        require(dist((c*x-s*y, s*x+c*y), target) < 1e-12)
    f = b["frame"]
    return dict(f, x=[c*i+s*j for i,j in zip(f["x"],f["y"])],
                y=[c*j-s*i for i,j in zip(f["x"],f["y"])])


def render(req):
    op = req.get("op")
    if op not in ("union", "intersection", "difference"):
        return projected_edges.render(req)
    a, b = req["a"], req["b"]
    if op == "intersection":
        require(dist(a["frame"]["z"], b["frame"]["z"]) < 1e-13)
        z = local(a, b["frame"]["origin"])[2]
        lo, hi = max(0, z), min(a["height"], z+b["height"])
        require(hi > lo)
        slab = dict(shifted(a, [0,0,lo]), height=hi-lo)
        through = dict(shifted(b, [0,0,lo-z-1]), height=hi-lo+2)
        size = max(bound(slab), bound(through))
        return projected.remove(projected.prism(slab, True),
            projected.remove(projected.block(size), projected.prism(through, True)))

    # Both placements reference a single local solid, even for moved operands.
    frame = rotated(a, b)
    identity = dict(origin=[0]*3, x=[1,0,0], y=[0,1,0], z=[0,0,1])
    tool = projected.prism(dict(a,frame=identity), True)
    size = max(bound(a), bound(b))
    stock = projected.block(size+1) if op == "union" else projected.prism(a, True)
    frames = [a["frame"], frame] if op == "union" else [frame]
    text = stock[:-2] + f'  use copyTool = part("{filename(tool)}")\n'
    for i, f in enumerate(frames):
        text += f'  copy{i} = cut(import: copyTool, origin: {attachment(f)})\n'
    others = [] if op == "union" else [stock.tool, *stock.additional.values()]
    result = Program(text + "}\n", tool, *others)
    return projected.remove(projected.block(size), result) if op == "union" else result
