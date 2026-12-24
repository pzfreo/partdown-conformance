"""An offset post or a square pocket meeting a spherical face."""
from math import asin, atan2, cos, dist, hypot, pi, sin, sqrt

from families.contacts import append
from families.followup import EPS, add_tool, require
from families.pivot import path
from families.separated import clip
from rounds import sweep
from solids import local, resize, shifted
from translate import place
from worker import rules, source


def contact(R,x,r,hole=False):
    offset = R-r if hole else R+r
    require(0<r<R and abs(x-r)<offset)
    c = sqrt(offset**2-(x-r)**2)
    u,v = (x-r)*R/offset,c*R/offset
    angle = atan2(u-x+r,v-c)
    if not hole and angle<0:
        angle += 2*pi
    mid = (angle+pi/2)/2
    return u,v,[c,x,c+r*cos(mid),x-r+r*sin(mid)]


def foot(base, feature, bevel):
    ball,post = base["a"],base["b"]
    require(ball["kind"]=="sphere" and post["kind"]=="box")
    require(base["op"] in ("union","difference"))
    hole = base["op"]=="difference"
    R,r = ball["radius"],feature["size"]
    o = ball["frame"]["origin"]
    x,y,z = [-v for v in local(post,o)]
    w,d,h = post["size"]
    pt, = feature["points"]
    i,j,k = local(post,pt)
    require(abs(i)<EPS and 0<j<d and 0<k<h and abs(dist(o,pt)-R)<EPS)
    require(0<r<R and 0<z<R<z+h and abs(x)<R)
    edge = sqrt(R*R-x*x)
    if bevel:
        t = atan2(edge,x)+2*asin(r/(2*R))
        u,v = R*cos(t),R*sin(t)
        c = edge-r if hole else edge+r
        section = rules.outline([tuple(rules.D(str(q)) for q in pt)
                                 for pt in ((0,u),(v,u),(c,x),(0,x))])
    else:
        u,v,end = contact(R,x,r,hole)
        c = end[0]
        section = path([0,u],[v,u],end,[0,x])
    require(-R<u<x and hypot(max(abs(y),abs(y+d)),z)<min(v,c) and max(c,v)<z+h)
    f = post["frame"]
    turn = dict(frame=dict(origin=o,x=f["z"],y=[-a for a in f["y"]],z=f["x"]))
    plane = place(o,f["y"],f["z"])
    if not hole:
        text = sweep(turn,section,True)
        bounds = dict(shifted(post,[u-x-r,0,0]),size=[x-u+2*r,d,h])
        text = clip(text,bounds,10*R)
        text = append(text,plane,rules.arc([0,-R],[0,R],[R,0]),"revolve({plan},axis:y,at:0)")
        return add_tool(text,post,False)
    # Make a slot reaching to the contact on the sphere. Replace the
    # interior of the turned section, trim to the sphere and remove the pocket.
    block = dict(kind="box",frame=shifted(post,[-2*R-x,-2*R-y,-2*R-z])["frame"],size=[4*R]*3)
    slot = dict(shifted(post,[u-x,0,0]),size=[x-u,d,3*R])
    text = add_tool(source(block),slot,True)
    text = append(text,plane,section,"revolve({plan},axis:y,at:0)")
    outside = path([0,-R],[0,R,R,0],[0,4*R],[4*R,4*R],[4*R,-4*R],[0,-4*R])
    text = append(text,plane,outside,"cut({plan},axis:y,at:0)")
    return add_tool(text,post,True)


def render(req):
    if req.get("op") in ("fillet","chamfer"):
        return foot(req["a"],req["feature"],req["op"]=="chamfer")
    return source(req)


def multiple(req):
    if req.get("op")=="direct":
        pts,radii = req["points"],req["values"]
        if req["action"]=="fillet_setback":
            # No three selected edges meet, so there is no setback patch.
            require(len(pts)==1 and len(radii)==2 and radii[1]>0)
            radii = radii[:1]
        else:
            require(req["action"]=="fillet_radii")
    elif req.get("op")=="fillet":
        pts = req["feature"]["points"]
        radii = [req["feature"]["size"]]*len(pts)
    else:
        return source(req)
    require(len(pts)==len(radii))
    base = req["a"]
    if len(pts)==1:
        return foot(base,dict(points=pts,size=radii[0]),False)
    ball,post = base["a"],base["b"]
    require(base["op"]=="union" and ball["kind"]=="sphere" and post["kind"]=="box")
    o,R = ball["frame"]["origin"],ball["radius"]
    f = post["frame"]
    q = local(post,o)
    w,d,h = post["size"]
    require(0 < -q[2] < R < h-q[2])
    sides,cuts = {},[]
    for pt,r in zip(pts,radii):
        p = local(post,pt)
        require(abs(dist(o,pt)-R)<EPS and 0<p[2]<h)
        hits = [(i,j) for i,width in enumerate((w,d)) for j in (0,1)
                if abs(p[i]-j*width)<EPS and 0<p[1-i]<post["size"][1-i]]
        require(len(hits)==1 and hits[0] not in sides)
        i,j = hits[0]
        sign = 1-2*j
        x = sign*(j*post["size"][i]-q[i])
        u,v,end = contact(R,x,r)
        require(-R<u<x and max(v,end[0])<h-q[2])
        sides[i,j] = x-u
        # Radial coordinate is along post Z. Local vertical points into
        # the post. Cut every point above this arc across its entire band.
        normal = [(1-2*i)*sign*t for t in f["yx"[i]]]
        plane = place(o,normal,f["z"])
        cuts.append((plane,path([v,u],end,[4*R,x],[4*R,u])))
    block = resize(post,sides)
    low = local(block,o)
    require(hypot(*(max(abs(a),abs(b-a)) for a,b in zip(low[:2],block["size"])),
                  low[2])<R and h-q[2]<3*R)
    text = source(block)
    for plane,section in cuts:
        text = append(text,plane,section,"cut({plan},axis:y,at:0)")
    return append(text,place(o,f["y"],f["z"]),rules.arc([0,-R],[0,R],[R,0]),
                  "revolve({plan},axis:y,at:0)")
