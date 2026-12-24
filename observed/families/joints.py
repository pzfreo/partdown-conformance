"""Straight runs at sharp changes of direction, in the stock frame."""
from math import dist, sqrt

from families.contacts import corner, section
from families.extensions import compact
from families.followup import add_tool, require, EPS
from families.pivot import mouth, path
from solids import local, shifted
from worker import rules, source


def witnesses(p, points, expected):
    require(len(points) == len(expected))
    require(all(any(dist(local(p, q), pt) < EPS for q in points) for pt in expected))


def narrow(p, f):
    base, pocket = p["a"], p["b"]
    require(base.get("kind") == "box" and pocket.get("kind") == "extrude")
    require(all(base["frame"][k] == pocket["frame"][k] for k in "xyz"))
    loop, = pocket["profile"]
    require(len(loop) == 8 and all("line" in e for e in loop))
    vs = [e["line"][0] for e in loop]
    (u, y), (v, _), (X, _), _, (_, Y), _, (x, _), _ = vs
    c = u-x
    r = f["size"]
    require(0 < c and 2*max(c,r) < min(X-x,Y-y))
    shape = [(x+c,y),(X-c,y),(X,y+c),(X,Y-c),(X-c,Y),(x+c,Y),(x,Y-c),(x,y+c)]
    require(all(dist(a,b) < EPS for a,b in zip(vs, shape)))
    witnesses(pocket, f["points"], [[(x+X)/2, t, 0] for t in (y,Y)])
    text = source(p)
    # Continue each strip across both chamfers. Its part outside the
    # polygon is already stock, so union clips the extra fill exactly.
    for t, sign in ((y,1),(Y,-1)):
        text = section(text, pocket, [x,t,0], (1,2), (sign,1), X-x, corner(r), True)
    return text


def foot(p, f):
    base, boss = p["a"], p["b"]
    require(base.get("kind") == boss.get("kind") == "box")
    require(all(base["frame"][k] == boss["frame"][k] for k in "xyz"))
    x,y,z = local(base, boss["frame"]["origin"])
    w,d,h = boss["size"]
    r = f["size"]
    require(abs(z-base["size"][2]) < EPS and 0 < r < min(y,h,base["size"][0]-x-w))
    witnesses(base, f["points"], [[x+w/2,y,z],[x+w,y+d/2,z]])
    # One strip extends into the common square. A transverse cylinder
    # removes everything there outside the second strip.
    text = section(source(p), base, [x,y,z], (1,2), (-1,1), w+r, corner(r), True)
    text = section(text, base, [x+w,y-r,z], (0,2), (1,1), r, rules.circle(r,r,r))
    return section(text, base, [x+w,y,z], (0,2), (1,1), d, corner(r), True)


def top(p, f):
    r = f["size"]
    if p.get("kind") == "box":
        w,d,h = p["size"]
        vs = [[0,0],[w,0],[w,d],[0,d]]
        require(0 < 2*r < min(w,d))
    else:
        require(p.get("kind") == "extrude")
        loop, = p["profile"]
        require(len(loop) == 6 and all("line" in e for e in loop))
        vs = [e["line"][0] for e in loop]
        w,t = vs[2]
        h = p["height"]
        require(vs == [[0,0],[w,0],[w,t],[t,t],[t,w],[0,w]] and 0 < 2*r < t < w-r)
    require(h > r)
    edges = list(zip(vs, vs[1:]+vs[:1]))
    witnesses(p, f["points"], [[(x+u)/2,(y+v)/2,h] for (x,y),(u,v) in edges])
    text = compact(p)
    for (x,y),(u,v) in edges:
        axis = int(y == v)
        sign = 1 if u > x or v < y else -1
        text = section(text, p, [min(x,u),min(y,v),h], (axis,2), (sign,-1),
                       abs(u-x)+abs(v-y), corner(r))
    if len(vs) == 6:
        # At the one re-entrant corner subtract only the intersection
        # of the cuts, restoring both quarter discs in their shared cube.
        pos = [t-r,t-r,h-r]
        cube = dict(kind="box",frame=shifted(p,pos)["frame"],size=[r,r,r])
        text = add_tool(text, cube, True)
        k = r/sqrt(2)
        disc = path([0,0],[r,0],[0,r,k,k])
        for axis in (0,1):
            text = section(text, p, pos, (axis,2), (1,1), r, disc, True)
    return text


def render(req):
    if req.get("op") != "fillet":
        return compact(req)
    p, f = req["a"], req["feature"]
    if p.get("op") == "difference":
        return mouth(req) if p["b"].get("kind") == "box" else narrow(p,f)
    if p.get("op") == "union":
        return foot(p,f)
    return top(p,f)


def notch(p, f):
    """Subtract the positive octant dilated by a ball centred at its apex."""
    from families.pivot import piece
    base, tool = p["a"], p["b"]
    require(base.get("kind") == tool.get("kind") == "box")
    require(all(base["frame"][k] == tool["frame"][k] for k in "xyz"))
    lo = local(base, tool["frame"]["origin"])
    r = f["size"]
    near = [q+r for q in lo]
    far = [a+b for a,b in zip(lo,tool["size"])]
    require(0 < r and all(0 < a < b < c < d for a,b,c,d in zip(lo,near,base["size"],far)))
    pts = [local(base,q) for q in f["points"]]
    require(len(pts) == 3)
    text = source(base)
    for i in range(3):
        require(any(lo[i] < q[i] < base["size"][i] and
                    all(abs(q[j]-lo[j]) < EPS for j in range(3) if i != j) for q in pts))
        start = near.copy()
        start[i] = lo[i]
        box = dict(kind="box", frame=shifted(base,start)["frame"],
                   size=[b-a for a,b in zip(start,far)])
        text = add_tool(text,box,True)
    frame = shifted(base,near)["frame"]
    for i,axis in enumerate("xyz"):
        rod = dict(kind="cylinder", radius=r, height=far[i]-near[i],
                   frame=dict(origin=frame["origin"],z=frame[axis],
                              x=frame["xyz"[(i+1)%3]],y=frame["xyz"[(i+2)%3]]))
        text = add_tool(text,rod,True)
    return piece(text,base,near,"x",None,path([0,-r],[0,r,r,0]),True)


def inner_l(req):
    from families.pivot import piece
    second = req["a"].get("op") == "fillet"
    prior = req["a"] if second else req
    p, f = prior["a"], prior["feature"]
    require(p.get("kind") == "extrude")
    loop, = p["profile"]
    require(len(loop)==6 and all("line" in e for e in loop))
    vs = [e["line"][0] for e in loop]
    w,t = vs[2]
    h = p["height"]
    require(vs == [[0,0],[w,0],[w,t],[t,t],[t,w],[0,w]])
    q = f["size"]
    pt, = f["points"]
    x,y,z = local(p,pt)
    require(0 < z < h and abs(x-t)+abs(y-t)<EPS and 0 < q < w-t)
    # The missing quadrant gains a spandrel up its full height.
    text = section(compact(p),p,[t,t,0],(0,1),(1,1),h,corner(q),True)
    if not second:
        return text
    pt, = req["feature"]["points"]
    r = req["feature"]["size"]
    x,y,z = local(p,pt)
    c = t+q
    require(c < x < w and abs(y-t)+abs(z-h)<EPS and 0 < r < min(t,h))
    # The other three quadrants of the circular cutter are either in
    # free space or already inside the straight-run cuts.
    for axis, pos in [(0,[t,c,h]),(1,[c,t,h])]:
        text = section(text,p,pos,(axis,2),(-1,-1),w-c,corner(r))
    k = r/sqrt(2)
    cap = path([q,0],[q+r,0],[q,-r,q+r-k,-r+k])
    return piece(text,p,[c,c,h],"x",None,cap,True)


def spatial(req):
    from families.followup import radial
    from rounds import sweep
    if req.get("op") != "fillet":
        return compact(req)
    p, f = req["a"], req["feature"]
    if p.get("op") == "difference":
        return notch(p,f)
    if p.get("kind") == "cylinder":
        r, h = p["radius"], p["height"]
        pt, = f["points"]
        require(dist(radial(p,pt),[r,h]) < EPS and 0 < r == f["size"] < h)
        k = r/sqrt(2)
        meridian = path([0,0],[r,0],[r,h-r],[0,h,k,h-r+k])
        return sweep(p,meridian,True)
    return inner_l(req)
