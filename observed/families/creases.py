"""Two earlier cylindrical rounds and the limiting upright ball."""
from math import dist, hypot, sqrt

from families.contacts import append, corner, section
from families.followup import EPS, require
from families.pivot import path
from solids import local, shifted
from translate import place
from worker import rules, source


def render(req, base=source, column=None):
    fs = []
    while req.get("op")=="fillet":
        fs.insert(0,req["feature"])
        req = req["a"]
    text = base(req)
    if not fs:
        return text
    inside = req.get("op")=="difference"
    if inside:
        p = req["b"]
        stock = req["a"]
        require(p["size"]==stock["size"]==[24,24,14] and
                dist(local(p,stock["frame"]["origin"]),[-4]*3)<EPS and
                all(dist(p["frame"][k],stock["frame"][k])<EPS for k in "xyz"))
        w,d,h = [a-4 for a in p["size"]]
    else:
        p = req
        w,d,h = p["size"]
    r = fs[0]["size"]
    pts = [local(p,q) for q in fs[0]["points"]]
    z0,sign = (0,1) if inside else (h,-1)
    require(0<2*r<min(w,d,h) and len(pts)==2 and all(abs(z-z0)<EPS for x,y,z in pts))
    require(any(abs(x)<EPS and r<y<d for x,y,z in pts) and
            any(abs(y)<EPS and r<x<w for x,y,z in pts))
    for i,length in ((0,d),(1,w)):
        text = section(text,p,[0,0,z0],(i,2),(1,sign),length,corner(r),inside)
    if len(fs)==1:
        return text
    last = fs[1]
    pt, = last["points"]
    x,y,z = local(p,pt)
    t = last["size"]
    require(len(fs)==2 and hypot(x,y)<EPS and 0<z<h and abs(z-z0)>r)
    require(t>=r,"smaller radius needs a rolling centre along an ellipse")
    require(2*t<min(w,d,h))
    if t > r:
        # At each height the disk reaches both earlier rounds tangentially.
        text = section(text,p,[0,0,0],(0,1),(1,1),h,rules.rect(t,t,t/2,t/2),inside)
        if inside and column is not None:
            return column(text, p, [t,t,0], t, r, h+1, cut=True)
        f = shifted(p,[t,t,0])["frame"]
        k = r/sqrt(2)
        if inside:
            profile = path([0,0],[t-r,0],[t,r,t-r+k,r-k],[t,h+1],[0,h+1])
        else:
            profile = path([0,0],[t,0],[t,h-r],[t-r,h,t-r+k,h-r+k],[0,h])
        op = "cut" if inside else "revolve"
        return append(text,place(f["origin"],[-v for v in f["y"]],f["x"]),profile,
                      op+"({plan},axis:y,at:0)")
    # In the corner column keep the upright cylinder up to the
    # stationary ball, and the ball beyond. Mirror for a room.
    text = section(text,p,[0,0,t if inside else 0],(0,1),(1,1),h-t,corner(t),inside)
    text = section(text,p,[0,0,0 if inside else h-t],(0,1),(1,1),t,
                   rules.rect(t,t,t/2,t/2),inside)
    f = shifted(p,[t,t,t if inside else h-t])["frame"]
    op = "cut" if inside else "revolve"
    return append(text,place(f["origin"],f["z"],f["x"]),rules.arc([0,-t],[0,t],[t,0]),
                  op+"({plan},axis:y,at:0)")
