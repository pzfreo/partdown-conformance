"""Circular sweeps of cap sections in the source frame, using Partdown 2."""
from math import dist, pi, sqrt

from families.contacts import append
from families.extensions import compact
from families.followup import EPS, require
from solids import local, shifted
from translate import loop, num, place, vec
from worker import source, rules


def path(start, *steps):
    result = "path(" + vec(start)
    for step in steps:
        if len(step) == 2:
            result += ",line(" + vec(step) + ")"
        else:
            result += ",arc(" + vec(step[:2]) + ",through:" + vec(step[2:]) + ")"
    return result + ")"


def profile(lo, hi, r, h, rotary):
    """Rounded bottom from z=0 to r and straight sides up to h."""
    k = r/sqrt(2)
    start = 0 if rotary else lo+r
    points = []
    if hi-r > start:
        points.append([hi-r,0])
    points.append([hi,r,hi-r+k,r-k])
    if h > r:
        points.append([hi,h])
    points.append([lo,h])
    if not rotary:
        if h > r:
            points.append([lo,r])
        points.append([lo+r,0,lo+r-k,r-k])
        # Use a straight implicit closure instead of repeating the initial point.
        return path([hi-r,0], *points[1:])
    return path([start,0], *points)


def piece(text, p, pos, direction, span, shape, cut=False):
    f = p["frame"]
    axis = f[direction]
    support = place(shifted(p,pos)["frame"]["origin"], rules.cross(axis,f["z"]),axis)
    if span is None:
        call = ("cut" if cut else "revolve")+"({plan},axis:y,at:0)"
    elif cut:
        call = "cut({plan},from:-"+num(span)+",depth:"+num(span)+")"
    else:
        call = "extrude({plan},"+num(span)+")"
    return append(text, support, shape, call)


def outline(p):
    edges, = p["profile"]
    i = next(i for i, edge in enumerate(edges) if "line" in edge)
    return loop(edges[i+1:] + edges[:i], 0, 0)


def tight(p, feature, block=None):
    """The centre path has two quarter circles and two sharp pivots."""
    cut = block is not None
    h, r = p["height"], feature["size"]
    require(0.5 < r < 3 and h > r and len(feature["points"]) == 1)
    x,y,z = local(p,feature["points"][0])
    require(6 < x < 19.5 and abs(y) < EPS and abs(z-(0 if cut else h)) < EPS)
    if cut:
        text = source(block)
        flat = shifted(p,[0,0,r])["frame"]
        region = outline(p)
        text = append(text,place(flat["origin"],flat["z"],flat["x"]),region,
                      "cut({plan},from:-"+num(h-r)+",depth:"+num(h-r)+")")
    else:
        text = compact(dict(p,height=h-r))
        # A half turn about the local y midline keeps the outline invariant.
        f = shifted(p,[0,20,h])["frame"]
        p = dict(p,frame=dict(f,y=[-a for a in f["y"]],z=[-a for a in f["z"]]))
    # At height z each straight run extends by sqrt(r²-(z-r)²).
    # Sweeping the full profiles avoids a collection of coincident half rods.
    text = piece(text,p,[6,0,0],"y",14-r,profile(0,20,r,r,False),cut)
    text = piece(text,p,[0,14,0],"x",8,profile(0,20,r,r,False),cut)
    text = piece(text,p,[0,20-r,0],"x",20-2*r,profile(6-r,20,r,r,False),cut)
    for cx,cy,radius in [(6,6,6),(6,14,6),(20-r,r,r),(20-r,20-r,r)]:
        text = piece(text,p,[cx,cy,0],"x",None,profile(0,radius,r,r,True),cut)
    return text


def render(req, split=False, corner=None):
    if req.get("op") == "difference":
        a,b = req["a"],req["b"]
        require(a.get("kind") == "box" and b.get("kind") == "extrude")
        f = b["frame"]
        return append(source(a),place(f["origin"],f["z"],f["x"]),
                      outline(b),
                      "cut({plan},from:-"+num(b["height"])+",depth:"+num(b["height"])+")")
    if req.get("op") not in ("fillet","shell"):
        return compact(req)
    edit = req["a"] if req["op"] == "shell" else req
    p = edit["a"]
    block = None
    if p.get("op") == "difference":
        block,p = p["a"],p["b"]
    require(p.get("kind") == "extrude" and len(p["profile"]) == 1)
    edges, = p["profile"]
    arcs = [s["arc"] for s in edges if "arc" in s]
    require(len(edges) == len(arcs)*2 and all(abs(abs(a["sweep"])-pi/2)<EPS for a in arcs))
    if len(arcs) == 4:
        for arc,(x,y,r) in zip(arcs,[(6,6,6),(19.5,.5,.5),(19.5,19.5,.5),(6,14,6)]):
            require(dist(arc["center"],[x,y]) < EPS and arc["radius"] == r)
        return tight(p,edit["feature"],block)
    require(len(arcs) == 6 and block is None, "need rounded L")
    return elbow(p,arcs,edit["feature"],req["feature"] if req["op"]=="shell" else None,split,corner)


def bisect(start, steps):
    # For a quarter turn from A to B with midpoint M, its centre is
    # the chord midpoint O displaced by -(M-O)/(sqrt(2)-1).
    out = []
    for step in steps:
        end = step[:2]
        if len(step)==2:
            out.append(step)
        else:
            mid = step[2:]
            o = [(x+y)/2 for x,y in zip(start,end)]
            c = [x-(m-x)/(sqrt(2)-1) for x,m in zip(o,mid)]
            r = dist(c,mid)
            require(max(abs(dist(c,v)-r) for v in (start,end))<EPS)
            for a,b in ((start,mid),(mid,end)):
                v = [(x+y)/2-z for x,y,z in zip(a,b,c)]
                scale = r/dist(v,[0,0])
                out.append(b+[x+scale*y for x,y in zip(c,v)])
        start = end
    return out


def elbow(p,arcs,f,shell,split=False,corner=None):
    """Start with the re-entrant quarter turn. Overlap it with two rounded arms."""
    from rounds import sweep
    h, r = p["height"], f["size"]
    big = arcs[0]["radius"]
    cx,cy = arcs[3]["center"]
    q = arcs[3]["radius"]
    a,b = cy-q,cx-q
    w = arcs[1]["center"][0]+big
    d = arcs[4]["center"][1]+big
    centers = [(big,big),(w-big,big),(w-big,a-big),(cx,cy),(b-big,d-big),(big,d-big)]
    require(all(dist(c,arc["center"]) < EPS and
                (arc["sweep"] < 0 if i==3 else arc["sweep"] > 0 and arc["radius"]==big)
                for i,(c,arc) in enumerate(zip(centers,arcs))))
    require(0 < r < big < min(a,b)/2 and cx < w-big and cy < d-big)
    x,y,z = local(p,f["points"][0])
    require(len(f["points"])==1 and abs(y)+abs(z)<EPS and big<x<w-big)
    t = 0
    if shell:
        t = shell["size"]
        x,y,z = local(p,shell["points"][0])
        require(len(shell["points"])==1 and abs(z-h)<EPS and 0<t<r)
    R = q+r
    extent = R+r/2
    far = 2*extent
    pts = [[q,r,R-r/sqrt(2),r-r/sqrt(2)],[q,h]]
    if t:
        inner = r-t
        pts.extend([[q+t,h],[q+t,r],[R,t,R-inner/sqrt(2),r-inner/sqrt(2)],[far,t]])
    else:
        pts.append([far,h])
    pts.append([far,0])
    core = shifted(p,[cx,cy,0])
    if split:
        pts = bisect([R,0],pts)
    text = sweep(core,path([R,0],*pts),rotary=True)
    support = place(core["frame"]["origin"], p["frame"]["z"], p["frame"]["x"])
    crop = (rules.rect(3*far,3*far,0,0), "-", rules.rect(extent,extent,-extent/2,-extent/2))
    text = append(text,support,crop,"cut({plan},from:-"+num(h+1)+",depth:"+num(h+2)+")")

    # Stop the straight walls at the tangencies of the concave turn.
    # Inside that quadrant only the rotary section defines the shell wall.
    k = r/sqrt(2)
    for end,pos,axis,length in [(a-r,[big,0,0],"y",w),(b-r,[0,d-big,0],"x",d)]:
        shape = path([end,0],[end,h],[0,h],[0,r],[r,0,r-k,r-k])
        text = piece(text,p,pos,axis,length-2*big,shape)

    # Each arm is the union of two swept strips and its four corner solids.
    # At the junction the fourth corner lies entirely in the other arm.
    for inset in ([0,t] if t else [0]):
        cut = inset > 0
        depth = h-inset+int(cut)
        rad = r-inset
        for width,height in ((w,a),(b,d)):
            left = cx if not cut and width == w else big
            bottom = cy if not cut and height == d else big
            text = piece(text,p,[left,0,inset],"y",width-big-left,
                         profile(inset,height-inset,rad,depth,False),cut)
            text = piece(text,p,[0,height-big,inset],"x",height-big-bottom,
                         profile(inset,width-inset,rad,depth,False),cut)
        for i in (0,1,2,4,5):
            if corner is not None:
                text = corner(text, p, [*centers[i],inset], big-inset, rad, depth, cut)
                continue
            shape = profile(0,big-inset,rad,depth,True)
            if split:
                k = rad/sqrt(2)
                steps = [[big-r,0],[big-inset,rad,big-r+k,rad-k],
                         [big-inset,depth],[0,depth]]
                shape = path([0,0],*bisect([0,0],steps))
            text = piece(text,p,[*centers[i],inset],"x",None,shape,cut)
    return text


def flare(p, f):
    """At height u above the bevel base, add a disc of radius rho+u to the core."""
    require(p.get("kind")=="extrude" and len(p["profile"])==2)
    _, hole = p["profile"]
    arcs = [e["arc"] for e in hole if "arc" in e]
    require(len(arcs)==4)
    rho = arcs[0]["radius"]
    h,d = p["height"], f["size"]
    require(0 < d < h and len(arcs)==4 and len(hole)==8)
    require(all(a["radius"]==rho and abs(a["sweep"]+pi/2)<EPS for a in arcs))
    (x,X),(y,Y) = [(min(axis),max(axis)) for axis in zip(*(a["center"] for a in arcs))]
    require(X-x > 2*EPS and Y-y > 2*EPS)
    require(all(any(dist(a["center"], [i,j]) < EPS for a in arcs)
                for i in (x,X) for j in (y,Y)))
    point, = f["points"]
    u,v,z = local(p,point)
    require(x<u<X and abs(v-y+rho)+abs(z-h)<EPS)
    text = source(p)

    def polygon(*pts):
        return rules.outline([tuple(rules.D(str(q)) for q in pt) for pt in pts])

    for axis,lo,hi,pos,length in [("y",y,Y,[x,0,h-d],X-x),("x",x,X,[0,Y,h-d],Y-y)]:
        section = polygon((lo-rho,0),(hi+rho,0),(hi+rho+d,d),(lo-rho-d,d))
        text = piece(text,p,pos,axis,length,section,True)
    section = polygon((0,0),(rho,0),(rho+d,d),(0,d))
    for u in (x,X):
        for v in (y,Y):
            text = piece(text,p,[u,v,h-d],"x",None,section,True)
    return text


def boss(p, t):
    """Parallel meridian. Convex arcs grow and a concave root shrinks."""
    from math import atan2, sin, cos
    from families.models import arc, line
    require(p.get("kind")=="revolve" and p["angle"]==2*pi)
    edges, = p["profile"]
    require(len(edges)==7 and "arc" in edges[3])
    w,h = edges[2]["line"][0]
    root = edges[3]["arc"]
    c,s = root["center"],root["radius"]
    (a,b),(x,z) = edges[4]["line"]
    theta = atan2(a-x,z-b)
    nx,ny = cos(theta),sin(theta)
    require(0<=theta<pi/2 and 0<t and abs(c[1]-h-s)<EPS)
    require(dist(c,[a+s*nx,b+s*ny])<EPS and w>c[0] and z>b)
    if t < s:
        start = [c[0],h+t]
        join = [arc(c,s-t,-pi/2,theta-pi)]
        side = [a+t*nx,b+t*ny]
    else:
        # Once the root vanishes intersect the two translated lines.
        start = side = [a+t*nx+(b+t*ny-h-t)*ny/nx,h+t]
        require(start[0]<w and h+t<z+t*ny)
        join = []
    return compact(dict(p,profile=[[
        line([0,-t],[w,-t]),arc([w,0],t,-pi/2,0),
        line([w+t,0],[w+t,h]),arc([w,h],t,0,pi/2),
        line([w,h+t],start),*join,line(side,[x+t*nx,z+t*ny]),
        arc([x,z],t,theta,pi/2),line([x,z+t],[0,z+t]),line([0,z+t],[0,-t])
    ]]))


def floor(p, f):
    """Fill a rectangular floor and its two end-wall stubs, then trim the mitres."""
    from families.contacts import section
    require(p.get("op")=="difference" and p["a"].get("op")=="difference")
    block,hole,slot = p["a"]["a"],p["a"]["b"],p["b"]
    for box in (block,hole,slot):
        require(box.get("kind")=="box" and
                all(box["frame"][k]==block["frame"][k] for k in "xyz"))
    x,y,z = local(block,hole["frame"]["origin"])
    a,b,_ = hole["size"]
    X,Y = x+a,y+b
    u,s,v = local(block,slot["frame"]["origin"])
    S = s+slot["size"][1]
    r = f["size"]
    require(u<0<x<u+slot["size"][0]<X and abs(v-z)<EPS and 0<2*r<min(a,b))
    require(y+r<s<S<Y-r and len(f["points"]) in (5,7))
    runs = [(x,y,1,1,a),(X,y,0,-1,b),(x,Y,1,-1,a),(x,S,0,1,Y-S),(x,y,0,1,s-y)]
    if len(f["points"])==7:
        require(S-s>2*r)
        runs.extend([(0,s,1,1,x),(0,S,1,-1,x)])
    text = source(p)
    k = r-r/sqrt(2)
    shape = path([0,0],[r,0],[0,r,k,k])
    for i,(left,bottom,axis,sign,length) in enumerate(runs):
        mid = [left,bottom,z]
        mid[1-axis] += length/2
        require(any(dist(local(block,q),mid)<EPS for q in f["points"]))
        # At a parted corner retain the intersection of both extended fills.
        text = section(text,block,[left,bottom,z],(axis,2),(sign,1),
                       length+(r if i>=5 else 0),shape,True)
        if i>=5:
            text = section(text,block,[x,min(bottom,bottom+sign*r),z],
                           (0,2),(1,1),r,rules.circle(r,r,r))
    return text


def ends(req):
    from families.contacts import corner, section
    from families.followup import radial
    from rounds import sweep
    if req.get("op") not in ("fillet", "chamfer"):
        return source(req)
    p, f = req["a"], req["feature"]
    r = f["size"]
    if req["op"] == "chamfer":
        require(p.get("kind")=="cylinder" and r==p["radius"] and 0<r<p["height"])
        pt, = f["points"]
        h = p["height"]
        require(dist(radial(p,pt),[r,h])<EPS)
        points = [(0,0),(r,0),(r,h-r),(0,h)]
        shape = rules.outline([tuple(rules.D(str(x)) for x in q) for q in points])
        return sweep(p,shape,True)
    if p.get("op")=="union":
        base,wall = p["a"],p["b"]
        require(base.get("kind")==wall.get("kind")=="box")
        require(all(base["frame"][k]==wall["frame"][k] for k in "xyz"))
        g,y,z = local(base,wall["frame"]["origin"])
        _,length,height = wall["size"]
        pt, = f["points"]
        a,b,c = local(base,pt)
        require(0<g and y<b<y+length and abs(a-g)+abs(c-z)<EPS and 0<r<height)
        require(abs(z-base["size"][2])<EPS)
        return section(source(p),base,[g,y,z],(2,0),(1,-1),length,corner(r,g),True)
    return mouth(req)


def mouth(req):
    """Cut a rectangular recess, then sweep the spandrel along its mouth."""
    from families.contacts import corner, section
    from families.followup import add_tool
    from profiles import rounded
    first = req["a"].get("op")=="fillet"
    base = req["a"]["a"] if first else req["a"]
    require(base.get("op")=="difference")
    p,tool = base["a"],base["b"]
    require(p.get("kind")==tool.get("kind")=="box")
    require(all(p["frame"][k]==tool["frame"][k] for k in "xyz"))
    h = p["size"][2]
    x,y,z = local(p,tool["frame"]["origin"])
    a,b,depth = tool["size"]
    require(0<z<h<z+depth)
    X,Y = x+a,y+b
    vertices = [(x,y),(X,y),(X,Y),(x,Y)]
    f = req["feature"]
    upright = not first and any(local(p,q)[2]<h-EPS for q in f["points"])
    rho = 0
    if first or upright:
        prior = req["a"]["feature"] if first else f
        rho = prior["size"]
        pts = [local(p,q) for q in prior["points"]]
        require(0<2*rho<min(a,b) and len(pts)==4)
        require(all(any(dist(q[:2],v)<EPS and z<q[2]<h for q in pts) for v in vertices))
        loop = rounded([[0,0],[a,0],[a,b],[0,b]],{i:("fillet",rho) for i in range(4)})
        hole = dict(kind="extrude",frame=tool["frame"],height=depth,profile=[loop])
        text = add_tool(source(p),hole,True)
        if upright:
            return text
    else:
        text = source(base)
    r = f["size"]
    require(0<r<min(x,y,p["size"][0]-X,p["size"][1]-Y,h-z))
    points = [local(p,q) for q in f["points"]]
    if rho:
        u,v,w = points[0]
        require(len(points)==1 and x+rho<u<X-rho and abs(v-y)+abs(w-h)<EPS)
    else:
        mids = [(x+a/2,y,h),(X,y+b/2,h),(x+a/2,Y,h),(x,y+b/2,h)]
        require(len(points)==4 and all(any(dist(q,m)<EPS for q in points) for m in mids))
    for left,bottom,axis,sign,length in [(x+rho,y,1,-1,a),(x+rho,Y,1,1,a),
                                         (x,y+rho,0,-1,b),(X,y+rho,0,1,b)]:
        text = section(text,p,[left,bottom,h],(axis,2),(sign,-1),length-2*rho,corner(r))
    k = r/sqrt(2)
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        u,v = (x if i<0 else X),(y if j<0 else Y)
        if rho:
            cap = path([rho,0],[rho+r,0],[rho,-r,rho+r-k,-r+k])
            text = piece(text,p,[u-i*rho,v-j*rho,h],"x",None,cap,True)
        else:
            # The two extended cuts meet at a mitre. Remove their
            # intersection by restoring the union of both quarter discs.
            pos = [min(u,u+i*r),min(v,v+j*r),h-r]
            box = dict(kind="box",frame=shifted(p,pos)["frame"],size=[r,r,r])
            text = add_tool(text,box,True)
            disc = path([0,0],[r,0],[0,r,k,k])
            text = section(text,p,[u+i*r,pos[1],h-r],(0,2),(-i,1),r,disc,True)
            text = section(text,p,[pos[0],v+j*r,h-r],(1,2),(-j,1),r,disc,True)
    return text
