"""Use sketch parallels of selected supports, keeping all other sides fixed."""
from math import hypot

from families.extensions import selected
from families.followup import EPS, require
from solids import box_faces, local, shifted
from translate import num, place
from worker import rules


def rect(x,y,u,v):
    require(x<u and y<v)
    return rules.rect(u-x,v-y,(x+u)/2,(y+v)/2)


def parallel(lines,axis,high,value,d,span):
    # One side coincides with the support. All other sides, including
    # rounded corners on positive offsets, remain outside the working window.
    bounds = [-span,-span,span,span]
    bounds[axis+2*high] = value
    key = "xy"[axis]+("Max" if high else "Min")
    lines.append(f"    {key} = {rect(*bounds)}")
    lines.append(f"    moved{key} = offset({key},{num(d)})")
    return "moved"+key


def stepped(lines,p,points,d):
    loop, = p["profile"]
    (k,i), = selected(p,points)
    require(k==0 and len(points)==1)
    vs = [e["line"][0] for e in loop]
    require([e["line"][1] for e in loop]==vs[1:]+vs[:1])
    w,h = vs[2]
    span = 4*(max(w,h,max(y for x,y in vs))+abs(d))
    if len(vs)==6:
        x,top = vs[4]
        require(vs==[[0,0],[w,0],[w,h],[x,h],[x,top],[0,top]] and 0<x<w and 0<h<top)
        if i==3:
            require(0<x+d<w)
            fixed = rect(0,0,w,h)
            mask = rect(0,h,w,top)
            moving = parallel(lines,0,1,x,d,span)
        else:
            require(i in (2,4))
            low = i==2
            require(abs((h-top if low else top-h)+d)<EPS)
            fixed = rect(0,0,x,top) if low else rect(x,0,w,h)
            mask = rect(x if low else 0,0,w if low else x,span/2)
            moving = parallel(lines,1,1,h if low else top,d,span)
        lines.extend(["    fixedStrip = "+fixed,"    window = "+mask,
                      "    shiftedStrip = "+moving+" & window","    profile = fixedStrip + shiftedStrip"])
    else:
        left,floor = vs[5]
        right = vs[3][0]
        require(i==5 and vs==[[0,0],[w,0],[w,h],[right,h],[right,floor],[left,floor],[left,h],[0,h]])
        require(0<floor<h and 0<left<right<w and abs(left+d-right)<EPS)
        moving = parallel(lines,0,1,left,d,span)
        lines.extend(["    base = "+rect(0,0,w,floor),"    rightStrip = "+rect(right,floor,w,h),
                      "    window = "+rect(0,floor,w,h),"    leftStrip = "+moving+" & window",
                      "    filled = base + leftStrip","    profile = filled + rightStrip"])


def render(req):
    p,points = req["a"],req["points"]
    d, = req["values"]
    require(d!=0)
    lines = []
    if p["kind"]=="box":
        faces = box_faces(p,points)
        w,b,h = p["size"]
        span = 4*(max(w,b,h)+abs(d))
        sides = sorted((i,k) for i,k in faces if i!=2)
        require(sides)
        bounds = [0,0,w,b]
        for i,k in sides:
            bounds[i+2*k] = (1 if k else -1)*span/2
        lines.append("    window = "+rect(*bounds))
        previous = "window"
        for j,(i,k) in enumerate(sides):
            moved = parallel(lines,i,k,p["size"][i]*k,d,span)
            name = "profile" if j==len(sides)-1 else f"stage{j}"
            lines.append(f"    {name} = {previous} & {moved}")
            previous = name
        dz = -d if (2,0) in faces else 0
        p = shifted(p,[0,0,dz])
        h += (d if (2,1) in faces else 0)-dz
    else:
        h = p["height"]
        if p["kind"]=="cylinder":
            point, = points
            x,y,z = local(p,point)
            r = p["radius"]
            require(0<z<h and abs(hypot(x,y)-r)<EPS and r+d>0)
            lines.extend(["    wall = "+rules.circle(r,0,0),"    profile = offset(wall,"+num(d)+")"])
        else:
            require(p["kind"]=="extrude")
            stepped(lines,p,points,d)
    require(h>0)
    frame = p["frame"]
    support = place(frame["origin"],frame["z"],frame["x"])
    return "\n".join(['partdown 2','part "Selected faces" {',f'  sketch plan on {support} {{',
                      *lines,'  }',f'  result = extrude(plan,{num(h)})','}',''])
