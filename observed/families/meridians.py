"""Successive meridian rounds and a circular segment across the turn axis."""
from math import atan2, dist, pi, sqrt, tau

from families.contacts import append
from families.extensions import compact
from families.followup import EPS, at, radial, require, third
from families.limits import trim
from families.models import arc, line
from translate import place
from worker import rules


def sizes(p, features, a, b):
    radii = [0, 0]
    for f in features:
        pt, = f["points"]
        hits = [i for i,v in enumerate((a,b)) if dist(radial(p,pt),v)<EPS]
        require(len(hits)==1 and not radii[hits[0]] and f["size"]>0)
        radii[hits[0]] = f["size"]
    return radii


def shoulder(p, edges, features):
    bottom,a = edges[1]["line"]
    b,top = edges[3]["line"]
    w,h = a
    u,z = b
    require(bottom == [w,0] and top[0]==u and top[1]>z>=h>0 and w>u>0)
    r,s = sizes(p,features,a,b)
    # For an outward unit normal (nx,ny), the tangency setbacks
    # along either incident line are radius * tan(turn/2).
    length = dist(a,b)
    nx,ny = (z-h)/length,(w-u)/length
    factor = ny/(1+nx)
    low,high = h-r*factor,z+s*factor
    theta = atan2(ny,nx)
    mid = []
    if (r+s)*factor > length:
        # The second centre moves on its vertical offset until the
        # two circles are externally tangent. Preserve the first centre.
        require(r*s>0)
        dx = u+s-(w-r)
        dz = sqrt((r+s)**2-dx**2)
        if dist(radial(p,features[0]["points"][0]),a)<EPS:
            high = low+dz
        else:
            low = high-dz
        theta = atan2(dz,dx)
    else:
        mid = [line(at([w-r,low],r,theta),at([u+s,high],s,theta-pi))]
    require(0<low and high<top[1])
    return [edges[0],line(bottom,[w,low]),
            *([arc([w-r,low],r,0,theta)] if r else []),*mid,
            *([arc([u+s,high],s,theta-pi,-pi)] if s else []),
            line([u,high],top),*edges[4:]]


def cap(p, edges, features):
    a,b = edges[1]["line"]
    w,h = b
    sphere = edges[2]["arc"]
    R,c = sphere["radius"],sphere["center"]
    r,s = sizes(p,features,a,b)
    require(a==[w,0] and c[0]==0 and abs(dist(b,c)-R)<EPS and
            h>c[1] and R>w>max(r,s) and edges[0]["line"][0]==[0,0])
    # The upper centre lies on the inset cylinder and inset sphere.
    z = c[1]+sqrt((R-s)**2-(w-s)**2)
    angle = atan2(z-c[1],w-s)
    first = [arc([w-r,r],r,-pi/2,0)] if r else []
    last = [arc([w-s,z],s,0,angle)] if s else []
    mid = []
    if z<r:
        require(first and last)
        trim(first[0]["arc"],last[0]["arc"])
    elif z>r:
        mid = [line([w,r],[w,z])]
    return [line([0,0],[w-r,0]),*first,*mid,*last,arc(c,R,angle,pi/2),edges[-1]]


def render(req):
    if req.get("op")=="fillet":
        p = req["a"]
        features = [req["feature"]]
        if p.get("op")=="fillet":
            features.insert(0,p["feature"])
            p = p["a"]
        require(p["kind"]=="revolve" and p["angle"]==tau)
        edges, = p["profile"]
        if len(edges)==4 and "arc" in edges[2]:
            profile = cap(p,edges,features)
        else:
            require(len(edges)==6 and all("line" in e for e in edges))
            profile = shoulder(p,edges,features)
        return compact(dict(p,profile=[profile]))
    if req.get("action")=="offset":
        p = req["a"]
        require(p["kind"]=="torus")
        R,r = p["major"],p["minor"]+req["values"][0]
        require(r>R>0)
        h = sqrt(r*r-R*R)
        f = p["frame"]
        plane = place(f["origin"],[-v for v in f["y"]],f["x"])
        shape = rules.arc([0,-h],[0,h],[R+r,0])
        return append('partdown 2\npart "Benchmark" {\n}\n',plane,shape,
                      "revolve({plan},axis:y,at:0)")
    return third(req)
