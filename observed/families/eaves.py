"""Round a ledge and its overhanging rim in either order."""
from math import atan2, dist, hypot, pi, sqrt

from families.contacts import append
from families.extensions import compact
from families.followup import EPS, add_tool, at, require
from families.models import round_rectangle
from families.pivot import path
from solids import local, shifted
from translate import num, place
from worker import rules, source


def profiles(rho,g,h,t,a,b,inner_first,back):
    """Coordinates increase outward from a corner axis and up from the ledge."""
    u,v = rho+a,rho+g-b
    low,high = -a,b
    theta = pi/2
    if g < a+b-EPS:
        rise = sqrt((a+b)**2-(v-u)**2)
        if inner_first:
            high = low+rise
        else:
            low = high-rise
        theta = atan2(rise,v-u)
    require(-h<low<=0 and 0<=high<t and max(a,b)<g)
    pts = [[rho,-h],[rho,low]]
    if a:
        pts.append([*at([u,low],a,theta),*at([u,low],a,(pi+theta)/2)])
    if v-u>EPS:
        pts.append([v,0])
    if b:
        pts.append([rho+g,high,*at([v,high],b,(theta-pi)/2)])
    pts += [[rho+g,t],[back,t]]
    over = path([back,-h],*pts)
    if not b:
        return over,None
    # Past a lone wall only the part of the outer arc above z=0 is kept.
    dx = sqrt(max(0,(b-high)*(b+high)))
    end = path([back,0],[v+dx,0],[rho+g,high,*at([v,high],b,atan2(-high,dx)/2)],
               [rho+g,t],[back,t])
    return over,end


def ring(base,xs,ys,h,t,shape):
    f = base["frame"]
    w,d = xs[1]-xs[0],ys[1]-ys[0]
    core = shifted(base,[xs[0],ys[0],0])["frame"]
    text = source(dict(kind="box",frame=core,size=[w,d,h+t]))
    X,Y,Z = [f[k] for k in "xyz"]
    def origin(i,j):
        return shifted(base,[xs[i],ys[j],h])["frame"]["origin"]
    for i,j,n,length in [(1,0,[-q for q in Y],w),(1,1,X,d),
                         (0,1,Y,w),(0,0,[-q for q in X],d)]:
        plane = place(origin(i,j),rules.cross(n,Z),n)
        text = append(text,plane,shape,"extrude({plan},"+num(length)+")")
    # Each horizontal section is a rectangle grown by a disk. Its four
    # full corner disks overlap the core and runs only inside that sum.
    for i in (0,1):
        for j in (0,1):
            n = [((2*i-1)*x+(2*j-1)*y)/sqrt(2) for x,y in zip(X,Y)]
            plane = place(origin(i,j),rules.cross(n,Z),n)
            text = append(text,plane,shape,"revolve({plan},axis:y,at:0)")
    return text


def render(req):
    fs = []
    while req.get("op")=="fillet":
        fs.insert(0,req["feature"])
        req = req["a"]
    if req.get("op")!="union":
        return compact(req)
    p,roof = req["a"],req["b"]
    if not fs:
        return add_tool(compact(p),roof,False)
    f = p["frame"]
    require(all(dist(f[k],roof["frame"][k])<EPS for k in "xyz"))
    lone = roof["kind"]=="box"
    if lone:
        w,d,h = p["size"]
        W,D,t = roof["size"]
        g = (W-w)/2
        require(abs(D-d-2*g)<EPS and dist(local(p,roof["frame"]["origin"]),[-g,-g,h])<EPS)
        rho = 0
    else:
        xs,ys,R = round_rectangle(roof)
        t = roof["height"]
        rho = xs[0]
        g = R-rho
        w,d = xs[1]+rho,ys[1]+rho
        require(abs(ys[0]-rho)<EPS)
        if p["kind"]=="box":
            h = p["size"][2]
            initial = fs.pop(0)
            require(dist(p["size"][:2],[w,d])<EPS and abs(initial["size"]-rho)<EPS)
            pts = [local(p,q) for q in initial["points"]]
            require(len(pts)==4 and all(any(dist(pt[:2],[x,y])<EPS and 0<pt[2]<h
                    for pt in pts) for x in (0,w) for y in (0,d)))
            if not fs:
                k = rho/sqrt(2)
                region = path([rho,0],[w-rho,0],[w,rho,w-rho+k,rho-k],[w,d-rho],
                              [w-rho,d,w-rho+k,d-rho+k],[rho,d],[0,d-rho,rho-k,d-rho+k],
                              [0,rho],[rho,0,rho-k,rho-k])
                from rounds import sweep
                return add_tool(sweep(dict(p,height=h),region),roof,False)
        else:
            h = p["height"]
            a,b,r = round_rectangle(p)
            require(dist(xs,a)+dist(ys,b)+abs(r-rho)<EPS)
        require(dist(local(p,roof["frame"]["origin"]),[0,0,h])<EPS)
    require(0<g<min(w,d)/2 and len(fs)<=2)
    a = b = 0
    for feat in fs:
        pts = [local(p,q) for q in feat["points"]]
        x,y,z = pts[0]
        require(abs(x-w/2)+abs(z-h)<EPS and feat["size"]>0)
        if abs(y)<EPS:
            require(not a and (len(pts)==1 or (not lone and len(pts)==8)))
            for X,Y,Z in pts:
                require(abs(Z-h)<EPS and abs(hypot(max(rho-X,X-w+rho,0),
                        max(rho-Y,Y-d+rho,0))-rho)<EPS)
            a = feat["size"]
        else:
            require(not b and abs(y+g)<EPS and len(pts)==1)
            b = feat["size"]
    over,end = profiles(rho,g,h,t,a,b,abs(local(p,fs[0]["points"][0])[1])<EPS,
                        -d if lone else 0)
    if not lone:
        return ring(p,xs,ys,h,t,over)
    # A whole slab plus the portion above the wall, sharing material.
    X,Y = f["x"],f["y"]
    plane = lambda x: place(shifted(p,[x,0,h])["frame"]["origin"],[-v for v in X],[-v for v in Y])
    if end:
        text = append('partdown 2\npart "Benchmark" {\n}\n',plane(w+g),end,
                      "extrude({plan},"+num(w+2*g)+")")
        rear = dict(shifted(p,[-g,d,h]),size=[w+2*g,g,t])
        text = add_tool(text,rear,False)
    else:
        text = source(roof)
    return append(text,plane(w),over,"extrude({plan},"+num(w)+")")
