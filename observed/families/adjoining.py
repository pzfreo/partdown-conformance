"""Sweep a rounded square by rolling the rims of its planar footprint."""
from math import cos, dist, hypot, pi, sin

from families.bends import pieces
from families.followup import add_tool, require, sector
from families.pivot import path
from families.placed_rims import validate_finish
from families.separated import clip
from rounds import sweep
from solids import local, shifted
from translate import num, place
from worker import append_cut, rules, source


def build(p, other, op, reverse, cavity=None):
    track = p["path"]
    require(len(track) in (3,4))
    # Reuse the section and curvature checks for each bend separately.
    for bend in track[1:3]:
        pieces(dict(p,path=[track[0],bend]))
    q = p["profile"][0][0]["arc"]
    r = q["radius"]
    w = r-q["center"][0]
    h = r-q["center"][1]
    lead = track[0]["line"]
    tail = track[3]["line"] if len(track)==4 else 0
    f = p["frame"]
    def point(c,t,d,s=0):
        if t == pi:
            return [c[0]-d,c[1]-s]
        return [c[0]+d*cos(t)+s*sin(t),c[1]-d*sin(t)+s*cos(t)]

    # Coordinates are local x,z. The tangent turns towards positive x.
    arcs = []
    t = 0
    end = [0,lead]
    length = lead+tail
    for bend in track[1:3]:
        R,a = (bend["arc"][k] for k in ("radius","angle"))
        c = point(end,t,R)
        arcs.append((c,R,t,t+a))
        t += a
        length += R*a
        end = point(c,t,-R)
    tip = point(end,t,0,tail)
    if reverse and op=="difference" and cavity is None:
        # A proof of separation from the entire curved portion permits
        # subtraction of just the straight runs.
        def clearance(x,y,z):
            X,Y,Z = local(other,shifted(p,[x,y,z])["frame"]["origin"])
            if other["kind"]=="box":
                return hypot(*(max(0,-u,u-v) for u,v in zip((X,Y,Z),other["size"])))
            require(other["kind"]=="cylinder")
            return hypot(max(0,hypot(X,Y)-other["radius"]),max(0,-Z,Z-other["height"]))

        def separated(arc,u,v,bound):
            c,R,start,stop = arc
            step = (stop-start)/128
            for j in range(128):
                x,z = point(c,start+(j+0.5)*step,u-R)
                if clearance(x,v,z) <= bound+(R-u)*step/2:
                    return False
            return True

        if all(separated(arc,0,0,hypot(w,h)) for arc in arcs):
            text = source(other)
        else:
            # If only the first bend's four corner squares miss the
            # stock, cut that bend as a sharp planar sector. Retain the
            # exact second meridian, including all four corner rounds.
            first = arcs[0]
            require(all(separated(first,s*(w-r/2),j*(h-r/2),hypot(r/2,r/2))
                        for s in (-1,1) for j in (-1,1)),
                    "cannot exclude reverse contact across adjacent turns")
            c,R,a,b = first
            g = shifted(p,[c[0],0,c[1]])["frame"]
            g["x"] = [cos(b)*x-sin(b)*z for x,z in zip(f["x"],f["z"])]
            g["z"] = [sin(b)*x+cos(b)*z for x,z in zip(f["x"],f["z"])]
            g["origin"] = shifted(dict(frame=g),[-R,0,-lead])["frame"]["origin"]
            turn,_ = pieces(dict(p,frame=g,path=[track[0],track[2]]))
            text = sector(turn,other,op,True)
            mask = path(point(c,a,-R-w),
                        point(c,b,-R-w)+point(c,b/2,-R-w),
                        point(c,b,w-R),
                        point(c,a,w-R)+point(c,b/2,w-R))
            text = append_cut(text,place(f["origin"],[-v for v in f["y"]],f["x"]),
                              mask,2*h,-h)
        rod = pieces(dict(p,path=track[:2]))[1][0]
        text = add_tool(text,rod,True)
        if tail:
            g = shifted(p,[tip[0],0,tip[1]])["frame"]
            g["z"] = [-sin(t)*x-cos(t)*z for x,z in zip(f["x"],f["z"])]
            g["x"] = [-cos(t)*x+sin(t)*z for x,z in zip(f["x"],f["z"])]
            text = add_tool(text,dict(rod,frame=g,height=tail),True)
        return text

    # Verify the local end masks. Until a quarter turn, both offset
    # curves run monotonically away from the end plane (R > w).
    # Beyond that, bound the centreline travel on each subinterval.
    def clear(origin,angle,center,error,normal):
        dx,dz = (a-b for a,b in zip(center,origin))
        projection = dx*sin(angle)+dz*cos(angle)
        require(dist(origin,center) > 2.05*w+error or
                projection+w*abs(sin(angle-normal))+error < 0,
                "end trim could reach a remote run")

    require(dist(tip,[0,0]) > 2.05*w)
    for origin,angle in (([0,0],pi),(tip,t)):
        for c,R,a,b in arcs:
            step = (b-a)/128
            for j in range(128):
                u = a+(j+0.5)*step
                if (u if angle==pi else t-u)+step/2 <= pi/2:
                    continue
                clear(origin,angle,point(c,u,-R),(R+w)*step/2,u)
        if t > pi/2:
            base,run,direction = (end,tail,t) if angle==pi else ([0,0],lead,0)
            for j in range(128):
                clear(origin,angle,point(base,direction,0,run*(j+0.5)/128),run/256,direction)

    loop = [[-w,0],[-w,lead]]
    for c,R,a,b in arcs:
        loop.append(point(c,b,-R-w)+point(c,(a+b)/2,-R-w))
    if tail:
        loop.append(point(tip,t,-w))
    loop.append(point(tip,t,w)+point(tip,t,0,w))
    if tail:
        loop.append(point(end,t,w))
    for c,R,a,b in reversed(arcs):
        loop.append(point(c,a,w-R)+point(c,(a+b)/2,w-R))
    loop.extend([[w,0],[-w,0,0,-w]])
    g = shifted(p,[0,h,0])["frame"]
    g = dict(origin=g["origin"],x=f["x"],y=f["z"],z=[-v for v in f["y"]])
    if cavity is not None:
        require(reverse and op=="difference")
        masks = [rules.arc(point(c,a,-1.05*w),point(c,a,1.05*w),point(c,a,0,1.05*w))
                 for c,a in (([0,0],pi),(tip,t))]
        return cavity(p, other, path(*loop), masks, length, lead, w, h, r)
    text = sweep(dict(frame=g,height=2*h),path(*loop))
    text = text[:-2]+f"  finish = fillet(edges(body0.start + body0.end,body0.sides),{num(r)})\n}}\n"
    # Only the two semicircular extensions lie in these local half disks.
    plane = place(f["origin"],g["z"],f["x"])
    for c,a in (([0,0],pi),(tip,t)):
        L = 1.05*w
        mask = rules.arc(point(c,a,-L),point(c,a,L),point(c,a,0,L))
        text = append_cut(text,plane,mask,4*h,-2*h)
    if other is None:
        return text
    if op=="intersection":
        reach = 4*(length+w+h+dist(f["origin"],other["frame"]["origin"])+
                   sum(other.get("size",[]))+other.get("height",0)+other.get("radius",0))
        return clip(text,other,reach)
    return add_tool(text,other,op=="difference")


def render(req):
    if req.get("kind")=="sweep":
        text = build(req,None,None,False)
    elif req.get("op") in ("union","intersection","difference"):
        reverse = req["b"]["kind"]=="sweep"
        a,b = ("b","a") if reverse else ("a","b")
        text = build(req[a],req[b],req["op"],reverse)
    else:
        text = source(req)
    validate_finish(text)
    return text
