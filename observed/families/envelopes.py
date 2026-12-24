"""Rounded circular walls and continuous fillets across a ramp."""
from math import dist, pi, sqrt

from families.chords import wedge
from families.contacts import append, corner
from families.followup import EPS, add_tool, require
from families.joints import witnesses
from families.pivot import path, piece
from rounds import sweep
from solids import local, shifted
from translate import num, place
from worker import append_cut, rules, source


def polygon(*pts):
    return rules.outline([tuple(rules.D(str(x)) for x in pt) for pt in pts])


def turned(radius, h, r):
    k = r/sqrt(2)
    a = radius-r
    steps = [[a,0]] if a>0 else []
    steps.extend([[radius,r,a+k,r-k],[radius,h-r],[a,h,a+k,h-r+k]])
    if a>0:
        steps.append([0,h])
    return path([0,0],*steps)


def curved(p, f):
    """Dilate the inset circular segments, then restore the vertex capsules."""
    loop, = p["profile"]
    first, last = loop
    R,h,r = last["arc"]["radius"], p["height"], f["size"]
    half = "line" in first
    d = last["arc"]["center"][0]
    require(0 < 2*r < h and R-r>abs(d))
    if half:
        require(d==0 and first["line"]==[[-R,0],[R,0]] and 2*r<R)
        plan = [(0,0),(0,R)]
        tips = [(R,0),(-R,0)]
    else:
        require(0<d<R-r and first["arc"]["center"]==[-d,0] and first["arc"]["radius"]==R)
        plan = [(R-d,0),(d-R,0)]
        tips = [(0,i*sqrt(R*R-d*d)) for i in (-1,1)]
    expected = [[x,y,h/2] for x,y in tips]+[[x,y,z] for x,y in plan for z in (0,h)]
    witnesses(p,f["points"],expected)
    frame = p["frame"]
    plane = place(frame["origin"],frame["z"],frame["x"])
    profile = turned(R,h,r)
    text = sweep(shifted(p,[-d,0,0]),profile,True)
    if half:
        u = sqrt((R-r)**2-r*r)
        # Only normals between the radial contact lines belong to the
        # circular side. A straight strip supplies the flat face.
        L = 3*R
        # End the sector at the chord. Below it only the straight
        # strip and vertex capsules may reach the cap.
        text = append_cut(text,plane,rules.rect(2*L,2*L,0,r-L),h+2,-h-1)
        for sign in (-1,1):
            m = sign*r/u
            clip = polygon((-L,-L*(2+abs(m))),(L,-L*(2+abs(m))),(L,L*m),(-L,-L*m))
            text = append_cut(text,plane,clip,h+2,-h-1)
        k = r/sqrt(2)
        # Use a straight closing chord.
        strip = path([r,h],[0,h-r,r-k,h-r+k],[0,r],[r,0,r-k,r-k])
        text = piece(text,p,[-u,0,0],"y",2*u,strip)
        vertices = [(-u,r),(u,r)]
    else:
        right = shifted(p,[d,0,0])["frame"]
        plane2 = place(right["origin"],[-v for v in frame["y"]],frame["x"])
        text = append(text,plane2,profile,"cut({plan},axis:y,at:0,outside:true)")
        c = sqrt((R-r)**2-d*d)
        for sign in (-1,1):
            # Remove the normal cone of this tip before adding its capsule.
            L = 3*R*max(1,d/c)
            clip = polygon((0,sign*c),(sign*L,sign*(c+L*c/d)),(-sign*L,sign*(c+L*c/d)))
            text = append_cut(text,plane,clip,h+2,-h-1)
        vertices = [(0,-c),(0,c)]
    for x,y in vertices:
        text = piece(text,p,[x,y,0],"x",None,turned(r,h,r))
    return text


def valley(p, f):
    floor,wall = p["a"],p["b"]
    require(floor.get("kind")==wall.get("kind")=="extrude")
    edges, = floor["profile"]
    require(len(edges)==6 and "arc" in edges[3])
    arc = edges[3]["arc"]
    k = arc["center"][1]
    require(abs(k)==1 and arc["radius"]==1 and abs(arc["sweep"]+k*pi/6)<EPS)
    r = f["size"]
    pt, = f["points"]
    require(-10<pt[0]<0 and abs(pt[1])+abs(pt[2])<EPS and r>0 and k*r<=1)
    # The change in slope is a 30 degree sector of a rotary spandrel.
    a = r-r/sqrt(2)
    shape = path([1,0],[1-k*r,0],[1,r,1-k*a,a])
    if k*r == 1:
        # The fill alone pinches on the rotation axis at this limit.
        # Back the entire sector with material inside the wall so its
        # meridian terminates on an axis segment instead of a point.
        require(wall["height"] >= r)
        shape = path([1,-r],[0,-r],[0,0],[1,r,1-a,a])
    plane = place([0,0,k],[k,0,0],[0,0,-k])
    text = append('partdown 2\npart "Benchmark" {\n}\n',plane,shape,"revolve({plan},axis:y,at:0)")
    L = 3*(1+r)
    sector = polygon((0,0),(L/sqrt(3),L),(0,L))
    crop = (rules.rect(4*L,4*L,0,0),"-",sector)
    text = append_cut(text,place([0,0,k],[0,k,0],[1,0,0]),crop,2*L,-L)
    p2,p1 = edges[2]["line"]
    for (x,z), (u,v) in [([-10,0],[0,0]),(p1,p2)]:
        length = dist((x,z),(u,v))
        direction = [(u-x)/length,0,(v-z)/length]
        plane = place([x,0,z],direction,[0,1,0])
        text = append(text,plane,corner(r),"extrude({plan},"+num(length)+")")
    return add_tool(add_tool(text,floor,False),wall,False)


def render(req):
    if req.get("op") not in ("fillet","chamfer"):
        return source(req)
    p,f = req["a"],req["feature"]
    if p.get("op")=="difference":
        return wedge(p,f)
    if p.get("op")=="union":
        return valley(p,f)
    return curved(p,f)


def extensions(req):
    from families.extensions import compact
    from families.followup import fourth
    if req.get("op") in ("fillet","chamfer"):
        p,f = req["a"],req["feature"]
        if p.get("op")=="union":
            # Both stopping walls occupy the exterior of the open
            # sweep. The same planar end cuts give flush contacts.
            return add_tool(valley(p["a"],f),p["b"],False)
        if p.get("kind")=="extrude" and len(p["profile"])==2:
            return wedge(p,f)
        return fourth(req)
    if req.get("kind")=="extrude" and len(req["profile"])==1:
        return compact(req)
    return source(req)
