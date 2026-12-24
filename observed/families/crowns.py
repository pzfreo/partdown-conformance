"""Crowned rail, circular hub, and the limit of a rolling end corner."""
from math import atan2, dist, hypot, pi, sqrt

from families.contacts import append
from families.followup import EPS, add_tool, at, require
from families.pivot import path
from rounds import sweep
from solids import local, shifted
from translate import num, place
from worker import append_cut, rules, source


def hub(text,p,R,H,b,r):
    # In plan view the hub and root circles are externally tangent.
    y = b+r
    x = sqrt((R+r)**2-y*y)
    u,v = R*x/(R+r),R*y/(R+r)
    angle = atan2(y,x)
    m,n = at([x,y],r,(-pi+angle-pi/2)/2)
    region = path([x,b],[u,v,m,n], [u,-v,-R,0], [x,-b,m,-n])
    f = p["frame"]
    return append(text,place(f["origin"],f["z"],f["x"]),region,
                  "extrude({plan},"+num(H)+")")


def crown(p,B,Z,R,r):
    k = B-r
    z = sqrt((R-r)**2-k*k)
    u,v = R*k/(R-r),R*z/(R-r)
    mid = at([k,z],r,atan2(z,k)/2)
    return path([-B,0],[B,0],[B,z],[u,v,*mid],[-u,v,0,R],
                [-B,z,-mid[0],mid[1]]),Z+z


def render(req):
    fs = []
    while req.get("op")=="fillet":
        fs.insert(0,req["feature"])
        req = req["a"]
    if not fs:
        return source(req)
    bar,p = req["a"],req["b"]
    require(req["op"]=="union" and bar["kind"]=="extrude" and p["kind"]=="cylinder")
    f = p["frame"]
    require(dist(bar["frame"]["origin"],f["origin"])<EPS and
            all(dist(bar["frame"][i],f[j])<EPS for i,j in zip("xyz","yzx")))
    (base,side,arc,other), = bar["profile"]
    R,Z,B,L = 3,2.5,1.5,14
    H,A = p["height"],p["radius"]
    top = Z+sqrt(R*R-B*B)
    require(A==4 and H==3 and bar["height"]==L and base["line"]==[[-B,0],[B,0]])
    require(arc["arc"]["center"]==[0,Z] and arc["arc"]["radius"]==R and
            abs(arc["arc"]["sweep"]-pi/3)<EPS and
            dist(side["line"][1],[B,top])+dist(other["line"][0],[-B,top])<EPS)
    rw = fs[0]["size"]
    pts = [local(p,q) for q in fs[0]["points"]]
    require(len(pts)==2 and 0<rw<B and all(any(abs(y-s*B)+abs(x-sqrt(A*A-B*B))<EPS
                and 0<z<H for x,y,z in pts) for s in (-1,1)))
    if len(fs)==1:
        return hub(source(bar),p,A,H,B,rw)
    a = fs[1]["size"]
    x,y,z = local(p,fs[1]["points"][0])
    require(0<a<B and abs(x-L)+abs(hypot(y,z-Z)-R)<EPS and abs(y)<B and z>Z)
    sequential = len(fs)==3
    sides = fs[2]["points"] if sequential else fs[1]["points"][1:]
    r = fs[-1]["size"] if sides else 0
    if sides:
        pts = [local(p,q) for q in sides]
        require(len(pts)==2 and 0<r<B and all(any(abs(y-s*B)+abs(z-top)<EPS and A<x<L
                for x,y,z in pts) for s in (-1,1)))
    require(not sequential or r>=a,"smaller side ball follows a noncircular path on the end ring")
    # Build only the upper half before turning the end cut, so the
    # continuation of the cutter below the crown cannot touch the sole.
    if r:
        section,level = crown(p,B,Z,R,r)
    else:
        section = path([-B,0],[B,0],[B,top-Z],[-B,top-Z,0,R])
    text = sweep(shifted(bar,[0,Z,0]),section)
    axis = shifted(p,[0,0,Z])["frame"]["origin"]
    m = a/sqrt(2)
    tool = path([R,L-a],[R-a,L,R-a+m,L-a+m],[R-a,L+1],[2*R,L+1],[2*R,L-a])
    text = append(text,place(axis,f["y"],f["z"]),tool,"cut({plan},axis:y,at:0)")
    text = add_tool(text,dict(shifted(p,[0,-B,0]),kind="box",size=[L,2*B,Z]),False)
    if sequential:
        # Turn sharply where the side run meets the end run. The
        # retained octant belongs to the ball at their common endpoint.
        k = r/sqrt(2)
        for s in (-1,1):
            u,v = L-r,s*(B-r)
            end = path([u,s*B],[L,v,u+k,v+s*k],[L+1,v],[L+1,s*(B+1)],[u,s*(B+1)])
            text = append_cut(text,place(f["origin"],f["z"],f["x"]),end,4*R,-3*R)
            if r==a:
                # The ring remains up to the radial plane through the
                # ball centre. A rectangular cut also removes that strip.
                tri = [(v,level),(s*2*B,level),(s*2*B,Z+2*B*(level-Z)/(B-r))]
                wedge = rules.outline([tuple(rules.D(str(x)) for x in q) for q in tri])
                at_end = shifted(p,[u,0,0])["frame"]["origin"]
                text = append_cut(text,place(at_end,f["x"],f["y"]),wedge,2*r,-2*r)
            else:
                text = add_tool(text,dict(shifted(p,[u,v if s>0 else -B-1,level]),kind="box",
                                         size=[r+1,r+1,2*R]),True)
        for s in (-1,1):
            center = shifted(p,[L-r,s*(B-r),level])["frame"]["origin"]
            text = append(text,place(center,f["y"],f["z"]),path([0,-r],[0,r,r,0]),
                          "revolve({plan},axis:y,at:0)")
    return hub(text,p,A,H,B,rw)
