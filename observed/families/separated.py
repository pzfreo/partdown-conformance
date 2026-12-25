"""Two disjoint bend masks, axis-tangent sections and finite rim flats."""
from math import ceil, cos, dist, hypot, pi, sin, sqrt, tau

from families.bends import pieces
from families.contacts import append
from families.followup import EPS, add_tool, require, sector
from families.pivot import outline, path
from rounds import sweep
from solids import local, shifted
from translate import loop, num, place
from worker import append_cut, rules, source


def clip(text, other, reach):
    f = other["frame"]
    plane = place(f["origin"], f["z"], f["x"])
    if other["kind"] == "box":
        w,d,h = other["size"]
        section = rules.rect(w,d,w/2,d/2)
    else:
        require(other["kind"] == "cylinder")
        h = other["height"]
        section = rules.circle(other["radius"],0,0)
    bound = rules.rect(2*reach,2*reach,0,0)
    text = append_cut(text,plane,bound,reach)
    text = append_cut(text,plane,bound,reach,-(h+reach))
    return append_cut(text,plane,(bound,"-",section),h,-h)


def bands(a, b, A, B, r, gap):
    """Alternate radial strips, keeping each clipping cylinder clear of the other turn."""
    def clearance(X, Y, turn):
        return min(hypot(X-Y+(Y+r)*cos(t), gap+(Y+r)*sin(t))-X-r
                   for t in (0,turn["angle"]))

    margin = min(clearance(A,B,b),clearance(B,A,a))
    require(margin > 0, "no positive clearance between equal radial offsets")
    n = ceil(2*r/(0.95*margin))
    for i in range(n):
        hi,lo = r-2*r*i/n, r-2*r*(i+1)/n
        for turn,X in ((a,A),(b,B)):
            strip = rules.rect(hi-lo,4*r,X+(hi+lo)/2,0)
            yield turn, X+(hi+lo+margin)/2, strip


def bends(p, other=None, op=None, reverse=False, banded=False):
    track = p["path"]
    require(len(track) > 2 and "line" in track[2], "adjoining bends have zero clearance for radial bands")
    require(len(track) in (4,5))
    a, first = pieces(dict(p,path=track[:3]))
    b, last = pieces(dict(p,path=track[2:],frame=first[-1]["frame"]))
    rods = [first[0], *last]
    A,B = (track[i]["arc"]["radius"] for i in (1,3))
    if B>A:
        A,B,a,b = B,A,b,a
    q = p["profile"][0][0]["arc"]
    r = abs(q["center"][0])+q["radius"]
    gap = track[2]["line"]
    # At fixed meridian radius u, squared distance to the smaller
    # centre increases from its endpoint value by
    # 2u ((A-B)(1-cos t) + gap sin t), nonnegative on [0,pi].
    near = hypot(gap,B-r)
    require(gap>0 and B>r and (banded or near>B+r))
    limit = (near+B+r)/2
    reach = 4*(A+B)+sum(s["height"] for s in rods)+1
    if other:
        reach += dist(p["frame"]["origin"],other["frame"]["origin"])
        reach += sum(other.get("size",[]))+other.get("radius",0)+other.get("height",0)
    subtract = reverse and op=="difference"
    if banded:
        turns = bands(a,b,A,B,r,gap)
    else:
        turns = ([(a,A+2*r,None)] if subtract else [])+[(b,limit,None)]
    if subtract:
        text = source(dict(kind="box",frame=shifted(a,[-reach]*3)["frame"],size=[2*reach]*3))
    else:
        text = None if banded else sector(a)
    for turn,L,strip in turns:
        f,t = turn["frame"],turn["angle"]
        edges, = turn["profile"]
        section = outline(turn) if len(edges)>1 else loop(edges,0,0)
        support = place(f["origin"],[-v for v in f["y"]],f["x"])
        call = "cut" if subtract else "revolve"
        if strip:
            section = (section,"&",strip)
        if text is None:
            text = sweep(turn,section,True)
        else:
            text = append(text,support,section,call+"({plan},axis:y,at:0)")
        R = 2*L
        x,y = (0,R) if t==pi/2 else (R*cos(t),R*sin(t))
        inside = (rules.arc([-R,0],[R,0],[0,R]),"&",rules.arc([-x,-y],[x,y],[y,-x]))
        outside = (rules.circle(L,0,0),"-",inside)
        if subtract:
            down = shifted(turn,[0,0,-reach])["frame"]
            text = append(text,place(down["origin"],f["z"],f["x"]),outside,
                          "extrude({plan},"+num(2*reach)+")")
        else:
            plane = place(f["origin"],f["z"],f["x"])
            text = append_cut(text,plane,outside,2*reach,-reach)
    for rod in rods:
        text = add_tool(text,rod,subtract)
    if other is None:
        return text
    if subtract or op=="intersection":
        return clip(text,other,4*reach)
    return add_tool(text,other,op=="difference")


def horn(p, other=None, op=None, reverse=False, rotate=False, quarters=False, disk=None):
    (edge,), = p["profile"]
    q = edge["arc"]
    r = q["radius"]
    require(q["center"]==[r,0] and q["sweep"]==tau)
    section = path([0,0],[2*r,0,r,-r],[0,0,r,r])
    f = p["frame"]
    if quarters:
        k = r/sqrt(2)
        section = path([0,0],[r,-r,r-k,-k],[2*r,0,r+k,-k],
                       [r,r,r+k,k],[0,0,r-k,k])
    if disk is not None:
        require(p["angle"] == tau)
        section = disk(r, -r)
    # Only the full revolution is invariant to this rotation. Leave
    # the clipping planes in the original frame.
    g = f
    if rotate:
        g = dict(f,x=[(x-y)/sqrt(2) for x,y in zip(f["x"],f["y"])],
                 y=[(x+y)/sqrt(2) for x,y in zip(f["x"],f["y"])])
    t = p["angle"]
    require(t in (pi,3*pi/2,tau))
    R = 4*r
    subtract = reverse and op=="difference"
    if other:
        require(other["kind"] in ("box","cylinder"))
        R += other.get("height",0)+other.get("radius",0)
        R += sum(other.get("size",[]))+dist(f["origin"],other["frame"]["origin"])
    if subtract:
        support = place(g["origin"],[-v for v in g["y"]],g["x"])
        block = dict(kind="box",frame=shifted(p,[-R]*3)["frame"],size=[2*R]*3)
        text = append(source(block),support,section,"cut({plan},axis:y,at:0)")
    else:
        text = sweep(dict(p,frame=g),section,True)
    if t!=tau:
        w = 2*R if t==pi else R
        outside = rules.rect(w,R,0 if t==pi else R/2,-R/2)
        if subtract:
            down = shifted(p,[0,0,-R])["frame"]
            text = append(text,place(down["origin"],f["z"],f["x"]),outside,
                          "extrude({plan},"+num(2*R)+")")
        else:
            text = append_cut(text,place(f["origin"],f["z"],f["x"]),outside,2*R,-R)
    if other is None:
        return text
    if subtract or op=="intersection":
        return clip(text,other,4*R)
    return add_tool(text,other,op=="difference")


def render(req, banded=False):
    op = req.get("op")
    if op=="fillet":
        p, feature = req["a"],req["feature"]
        R,h,r = p["radius"],p["height"],feature["size"]
        pt, = feature["points"]
        x,y,z = local(p,pt)
        require(p["kind"]=="cylinder" and abs(z-h)+abs(hypot(x,y)-R)<EPS)
        require(h>R>r>0 and R-r>1e-6)
        d,k = R-r,r/sqrt(2)
        return sweep(p,path([0,0],[R,0],[R,h-r],[d,h,d+k,h-r+k],[0,h]),True)
    def turns(*args):
        return bends(*args,banded=banded)

    for kind,make in (("sweep",turns),("revolve",horn)):
        if req.get("kind")==kind:
            return make(req)
        if op in ("union","intersection","difference"):
            for key,other in (("a","b"),("b","a")):
                if req[key].get("kind")==kind:
                    return make(req[key],req[other],op,key=="b")
    return source(req)
