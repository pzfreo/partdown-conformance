"""An offset post or a square pocket meeting a spherical face."""
from math import asin, atan2, cos, dist, hypot, pi, sin, sqrt

from families.contacts import append
from families.followup import EPS, add_tool, require
from families.pivot import path
from families.separated import clip
from rounds import sweep
from solids import local, shifted
from translate import place
from worker import rules, source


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
        require(not hole)
        c = sqrt((R+r)**2-(x-r)**2)
        u,v = (x-r)*R/(R+r),c*R/(R+r)
        angle = atan2(u-x+r,v-c)
        if angle<0:
            angle += 2*pi
        mid = (angle+pi/2)/2
        section = path([0,u],[v,u],[c,x,c+r*cos(mid),x-r+r*sin(mid)],[0,x])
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
    # interior of the cone, trim to the sphere and remove the pocket.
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
