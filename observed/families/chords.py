"""Cross sections of cylindrical stock, using straight setbacks and tangencies."""
from math import asin, cos, dist, pi, sin, sqrt

from families.followup import EPS, require
from families.pivot import path
from rounds import sweep
from solids import local
from translate import place
from worker import append_cut, source


def bevel(p, points, flat, chord):
    loop, = p["profile"]
    straight, turn = loop
    a = turn["arc"]
    r = a["radius"]
    require(straight["line"] == [[-r,0],[r,0]] and a["center"] == [0,0])
    require(a["start"] == 0 and a["sweep"] == pi and 0 < max(flat,chord) < r)
    sides = set()
    for pt in points:
        x,y,z = local(p,pt)
        require(abs(abs(x)-r)+abs(y)<EPS and 0<z<p["height"])
        sides.add(1 if x>0 else -1)
    require(len(sides)==len(points) and 1 in sides)
    # A chord of length d subtends twice asin(d/2R).
    angle = 2*asin(chord/(2*r))
    x,y = r*cos(angle),r*sin(angle)
    last = [-x,y] if -1 in sides else [-r,0]
    shape = path([flat-r if -1 in sides else -r,0],[r-flat,0],[x,y],[*last,0,r])
    return sweep(p,shape)


def keyway(p, f):
    require(p.get("op")=="union" and p["a"].get("op")=="difference")
    block, bore, key = p["a"]["a"],p["a"]["b"],p["b"]
    require(block.get("kind")==key.get("kind")=="box" and bore.get("kind")=="cylinder")
    require(all(key["frame"][k]==block["frame"][k] for k in "xyz"))
    require(dist(bore["frame"]["z"],block["frame"]["z"])<EPS)
    ox,oy,oz = local(block,bore["frame"]["origin"])
    x,y,z = local(block,key["frame"]["origin"])
    w,b,h = key["size"]
    a,r,R = b/2,f["size"],bore["radius"]
    require(abs(y+a-oy)+abs(z)+abs(h-block["size"][2])<EPS and oz<=0<=h<=oz+bore["height"])
    require(0 < a+r < R-r)
    cx,cy = sqrt((R-r)**2-(a+r)**2),a+r
    require(x-ox<cx and x+w-ox>R and len(f["points"])==2)
    for sign in (-1,1):
        require(any(dist(local(block,q)[:2],[ox+sqrt(R*R-a*a),oy+sign*a])<EPS
                    and 0<local(block,q)[2]<h for q in f["points"]))
    # Sketch the void. Each small arc is internally tangent to the
    # bore and tangent to the key's straight side.
    u,v = cx/(R-r),cy/(R-r)
    scale = r/sqrt(2-2*v)
    mx,my = cx+scale*u,cy+scale*(v-1)
    start = x-ox
    shape = path([start,-a],[cx,-a],[R*u,-R*v,mx,-my],[-R,0,0,-R],
                 [R*u,R*v,0,R],[cx,a,mx,my],[start,a])
    frame = block["frame"]
    plane = place(bore["frame"]["origin"],frame["z"],frame["x"])
    return append_cut(source(block),plane,shape,bore["height"],-bore["height"])


def render(req):
    if req.get("op")=="direct":
        require(req["action"]=="chamfer_two")
        edge, face = req["points"]
        require(abs(local(req["a"],face)[1]) < EPS)
        return bevel(req["a"],[edge],*req["values"])
    if req.get("op")=="chamfer":
        f = req["feature"]
        return bevel(req["a"],f["points"],f["size"],f["size"])
    if req.get("op")=="fillet":
        return keyway(req["a"],req["feature"])
    return source(req)


def lens(p,f):
    a,b = [e["arc"] for e in p["profile"][0]]
    R,d,r = a["radius"],b["center"][0],f["size"]
    require(a["center"]==[-d,0] and b["center"]==[d,0] and b["radius"]==R)
    require(0 < r < R-d and 0 < d < R)
    tip = sqrt(R*R-d*d)
    points = [local(p,pt) for pt in f["points"]]
    require(len(points) in (1,2))
    for sign in (1,-1)[:len(points)]:
        require(any(dist(pt[:2],[0,sign*tip])<EPS and 0<pt[2]<p["height"] for pt in points))
    cy = sqrt((R-r)**2-d*d)
    x,y = r*d/(R-r), R*cy/(R-r)
    start = [x,-y] if len(points)==2 else [0,-tip]
    steps = [[x,y,R-d,0],[-x,y,0,cy+r],[-start[0],start[1],d-R,0]]
    if len(points)==2:
        steps.append([x,-y,0,-cy-r])
    return sweep(p,path(start,*steps))


def wedge(p,f):
    from families.contacts import corner, section
    if p.get("kind") == "extrude":
        base = p
        outer, hole = p["profile"]
        h = p["height"]
        w,d = outer[2]["line"][0]
        require([e["line"][0] for e in outer] == [[0,0],[w,0],[w,d],[0,d]])
    else:
        base = p["a"]
        require(base.get("kind")=="box")
        w,d,h = base["size"]
    pt, = f["points"]
    x,y,z = local(base,pt)
    r = f["size"]
    require(0<x<w and abs(y)+abs(z-h)<EPS and 0<r<min(h,d))
    # Cut through the actual void. Its containment in the wedge is
    # tested by Springcraft, never assumed to drop the original hole.
    if f["act"]=="fillet":
        shape = corner(r)
    else:
        from worker import rules
        require(f["act"]=="chamfer")
        size,zero = rules.D(str(r)),rules.D(0)
        shape = rules.outline([(zero,zero),(size,zero),(zero,size)])
    return section(source(p),base,[0,0,h],(1,2),(1,-1),w,shape)


def slight(p,f):
    from families.contacts import append, corner, section
    from families.followup import add_tool
    from families.joints import witnesses
    from solids import shifted
    from translate import num
    from worker import rules
    vs = [e["line"][0] for e in p["profile"][0]]
    w,d = vs[2]
    mid,y = vs[3]
    h,r = p["height"],f["size"]
    require(vs==[[0,0],[w,0],[w,d],[w/2,y],[0,d]] and 0<d-y<w/10)
    require(0<2*r<min(h,y,w))
    witnesses(p,f["points"],[[(a+c)/2,(b+e)/2,h] for (a,b),(c,e) in zip(vs,vs[1:]+vs[:1])])
    # The concave side is the larger of two linear height functions
    # at each x. Rounding shifts both planes equally at each z, so
    # their union retains the exact mitre on the midplane.
    L = 3*max(w,d,h)
    k = r/sqrt(2)
    shape = path([0,0],[0,h-r],[-r,h,-r+k,h-r+k],[-L,h],[-L,0])
    text = 'partdown 2\npart "Benchmark" {\n}\n'
    for sign in (-1,1):
        m = sign*(d-y)/mid
        u = 1/sqrt(1+m*m)
        X,Y,Z = [p["frame"][i] for i in "xyz"]
        direction = [u*(a+m*b) for a,b in zip(X,Y)]
        normal = rules.cross(Z,direction)
        org = shifted(p,[mid-u*L,y-u*m*L,0])["frame"]["origin"]
        text = append(text,place(org,direction,normal),shape,"extrude({plan},"+num(2*L)+")")
    for x0,y0,sx,sy in [(-3*L,-3*L,3*L,6*L),(w,-3*L,3*L,6*L),(0,-3*L,w,3*L)]:
        box = dict(kind="box",frame=shifted(p,[x0,y0,-1])["frame"],size=[sx,sy,h+2])
        text = add_tool(text,box,True)
    text = section(text,p,[0,0,h],(1,2),(1,-1),w,corner(r))
    for x,sign in ((0,1),(w,-1)):
        text = section(text,p,[x,0,h],(0,2),(sign,-1),d+r,corner(r))
    return text


def rims(req):
    if req.get("op") not in ("fillet","chamfer"):
        return source(req)
    p,f = req["a"],req["feature"]
    if p.get("op")=="difference":
        return wedge(p,f)
    require(p.get("kind")=="extrude" and len(p["profile"])==1)
    return lens(p,f) if len(p["profile"][0])==2 else slight(p,f)
