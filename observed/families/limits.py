"""Rolling contacts on short sides, collapsed cores and drafted pockets."""
from math import atan2, dist, pi, sqrt, tau

from families.extensions import compact
from families.followup import EPS, add_tool, require, tangent
from families.models import arc, inset_edges, line
from families.pivot import path, piece
from rounds import sweep
from solids import local, shifted
from translate import place
from worker import source, rules


def plate(p, f):
    """The allowed half-thickness limit is the dilation of a planar core."""
    loop, = p["profile"]
    vs = [e["line"][0] for e in loop]
    h = p["height"]
    r = h/2
    require(h == 6 and len(vs) == 4 and abs(f["size"]-r) <= 1e-6)
    return dilated_core(p,f,vs,h,r)


def formed(req):
    """Use only the plate offsets explicitly granting a second solid in tight.rs."""
    if req.get("op")!="fillet":
        return source(req)
    p,f = req["a"],req["feature"]
    require(p["kind"]=="extrude" and p["height"]==6)
    loop, = p["profile"]
    vs = [e["line"][0] for e in loop]
    require(len(vs)==4 and len(f["points"])==12)
    # Compare the generated floating-point values directly. Reversing
    # the generator subtraction can round the last offset above 1e-6.
    require(f["size"] in {3-under for under in (5e-8,2e-7,1e-6)})
    return dilated_core(p,f,vs,6,3)


def dilated_core(p,f,vs,h,r):
    from edges import roll
    core = inset_edges(p, f, vs, h, r)
    if core[0] == core[3] and core[1] == core[2]:
        # A segment sweeps a capsule. A point sweeps a sphere.
        a, b = core[:2]
        require(a[1] == b[1] and b[0] >= a[0])
        length = b[0]-a[0]
        k = r/sqrt(2)
        steps = [[r,0,k,-k]]
        if length:
            steps.append([r,length])
        steps.append([0,length+r,k,length+k])
        frame = shifted(p,[*a,r])["frame"]
        return sweep(dict(frame=dict(origin=frame["origin"],x=frame["y"],
                                     y=frame["z"],z=frame["x"])),
                     path([0,-r],*steps),True)
    require(all(rules.orient(core[i-1],v,core[(i+1)%4]) > 0 for i,v in enumerate(core)))
    return source(roll(p,core,[arc([0,r],r,-pi/2,pi/2),line([0,h],[0,0])]))


def trim(left, right):
    """Clip adjacent circular profiles at their first common boundary."""
    a,b = left["center"], right["center"]
    r,s = left["radius"], right["radius"]
    length = dist(a,b)
    require(abs(r-s)<length<r+s)
    along = (length*length+r*r-s*s)/(2*length)
    across = sqrt(r*r-along*along)
    u,v = [(y-x)/length for x,y in zip(a,b)]
    hits = []
    for sign in (-1,1):
        x,y = a[0]+along*u-sign*across*v,a[1]+along*v+sign*across*u
        turns = [(atan2(y-c[1],x-c[0])-q["start"])%tau for q,c in ((left,a),(right,b))]
        if all(0<t<q["sweep"] for t,q in zip(turns,(left,right))):
            hits.append(turns)
    require(len(hits)==1)
    first,last = hits[0]
    left["sweep"] = first
    right["start"] += last
    right["sweep"] -= last


def short(p, features):
    loops = p["profile"]
    require(len(loops) in (1,2) and len(loops[-1])==4)
    vs = [e["line"][0] for e in loops[-1]]
    if len(loops)==2:
        vs.reverse()
    a,b,c,d = vs
    require(a == [0,0] and b[1]==0 and b[0]>0 and c[1]==d[1]>0)
    first,last = a,b
    left = right = None
    for f in features:
        pt, = f["points"]
        x,y,z = local(p,pt)
        require(0<z<p["height"] and abs(y)<EPS)
        if abs(x)<EPS and left is None:
            start,left,first = tangent(d,a,a,b,f["size"])
        elif abs(x-b[0])<EPS and right is None:
            last,right,end = tangent(a,b,b,c,f["size"])
        else:
            require(False)
    if first[0] > last[0]:
        require(left and right)
        trim(left["arc"],right["arc"])
    edges = [line(d,start if left else a)]
    if left:
        edges.append(left)
    if first[0]<last[0]:
        edges.append(line(first,last))
    if right:
        edges.append(right)
    edges.extend([line(end if right else b,c),line(c,d)])
    tool = dict(p,profile=[edges])
    if len(loops)==1:
        return compact(tool)
    return add_tool(source(dict(p,profile=loops[:1])),tool,True)


def render(req):
    if req.get("op") == "fillet":
        p,f = req["a"],req["feature"]
        if p.get("op")=="fillet":
            return short(p["a"],[p["feature"],f])
        if p.get("kind")=="extrude":
            return plate(p,f) if len(f["points"])==12 else short(p,[f])
        if p.get("op") == "difference":
            return floor(p,f)
    if req.get("op") == "union":
        return cavity(req)
    if req.get("op") == "difference":
        return cavity(req["b"], source(req["a"]))
    return source(req)


def strip(p):
    """Replace the two sloped half-space clips by their trapezoid."""
    base,lo,hi = p["a"]["a"],p["a"]["b"],p["b"]
    n = lo["frame"]["x"]
    along = 0 if n[0]>0 else 1
    require(n[along]>0 and n[1-along]==0 and n[2]>0)
    h = base["size"][2]
    x,y,z = base["frame"]["origin"]
    if along:
        x,y = y,x
    require(z==0 and x<0 and y>0)
    t = n[2]/n[along]
    w = base["size"][along]+2*x
    require(dist(hi["frame"]["x"],[-n[0],-n[1],n[2]])<EPS)
    pts = [[0,0],[w,0],[w+t*h,h],[-t*h,h]]
    span = base["size"][1-along]
    frame = (dict(origin=[y,0,0],x=[0,1,0],y=[0,0,1],z=[1,0,0]) if along else
             dict(origin=[0,y+span,0],x=[1,0,0],y=[0,0,1],z=[0,-1,0]))
    return dict(kind="extrude",frame=frame,height=span,
                profile=[[line(a,b) for a,b in zip(pts,pts[1:]+pts[:1])]])


def cavity(p, stock=None):
    cones = []
    while p.get("op")=="union" and p["b"].get("kind")=="cone":
        cones.append(p["b"])
        p = p["a"]
    require(p.get("op")=="union" and p["a"].get("op")==p["b"].get("op")=="intersection")
    cut = stock is not None
    text = add_tool(stock,strip(p["a"]),True) if cut else source(p["a"])
    text = add_tool(text,strip(p["b"]),cut)
    for cone in reversed(cones):
        h = cone["height"]
        pts = [(0,0),(cone["bottom"],0),(cone["top"],h),(0,h)]
        shape = rules.outline([tuple(rules.D(str(x)) for x in pt) for pt in pts])
        text = piece(text,cone,[0,0,0],"x",None,shape,cut)
    return text


def floor(p,f):
    from families.contacts import section
    text = cavity(p["b"],source(p["a"]))
    cone = p["b"]["b"]
    slope = (cone["top"]-cone["bottom"])/cone["height"]
    c = 1/sqrt(1+slope*slope)
    s = c*slope
    r = f["size"]
    d = r*(1-s)/c
    require(0 < cone["bottom"] < d and slope > 0)
    w,b,_ = p["a"]["size"]
    a,b = w-8,b-8
    pt, = f["points"]
    require(dist(pt,[a/2,0,0])<EPS)
    # Extend the cylindrical fill through the end walls, clipped by
    # the original pocket. The contact lies on the wall x = -z tan(alpha).
    k = r/sqrt(2+2*s)
    shape = path([0,0],[d,0],[d-r*c,r*(1-s),d-k*c,r-k*(1+s)])
    for axis,width,length in ((0,a,b),(1,b,a)):
        for i in (0,1):
            pos = [3,3,4]
            pos[axis] = 4+i*width
            text = section(text,p["a"],pos,(axis,2),(1-2*i,1),length+2,shape,True)
    return text
