"""Independent cubic segments for a regular octagonal control polygon."""
from math import cos, dist, hypot, pi, sin
import re

from families import bowed, imported
from families.followup import require
from split import POINT
from translate import vec


def coefficients(a,b,c,d):
    return list(zip(*[((x+4*y+z)/6, (z-x)/2, (x-2*y+z)/2, (-x+3*y-3*z+w)/6)
                       for x,y,z,w in zip(a,b,c,d)]))


def at(poly,t):
    return tuple(a+t*(b+t*(c+t*d)) for a,b,c,d in zip(*poly))


def samples(poly):
    def speeds(u):
        a,b,c,d = [at(poly,t) for t in (0,u,1-u,1)]
        return dist(a,b)/u,dist(b,c)/(1-2*u),dist(c,d)/u

    lo,hi = .25,.375
    for _ in range(48):
        u = (lo+hi)/2
        left,middle,right = speeds(u)
        if left > middle:
            lo = u
        else:
            hi = u
    require(max(abs(left-middle),abs(right-middle)) < 1e-12)
    return [at(poly,t) for t in (u,1-u,1)]


def section(s):
    p = s["ctrl"]
    require(s["degree"]==3 and len(p)==11 and p[:3]==p[-3:]
            and s["knots"]==list(range(15)), "requires eight periodic cubic spans")
    center = tuple((a+b)/2 for a,b in zip(p[0],p[4]))
    radius = dist(center,p[0])
    require(radius>0)
    for i,q in enumerate(p):
        ref = (center[0]+radius*cos(i*pi/4),center[1]+radius*sin(i*pi/4))
        require(dist(q,ref)<1e-13, "requires regular octagonal controls")
    spans = [coefficients(*p[i:i+4]) for i in range(8)]
    commands = [vec(spans[0][0])]
    for i,poly in enumerate(spans):
        points = samples(poly)
        points[-1] = spans[(i+1)%8][0]
        commands.append("spline(["+",".join(map(vec,points))+"])")
    return "path("+",".join(commands)+")",max(hypot(*q) for q in p)


def check(text):
    command = rf"spline\(\[{POINT},{POINT},{POINT}\]\)"
    loop = rf"path\({POINT}(?:,{command}){{8}}\)"
    bowed.check(re.sub(loop,"circle(r:1,center:[0,0])",text))


def verify(text,tool=None):
    imported.check(text,tool,check)


def render(req):
    op = req.get("op")
    reverse = False
    if op:
        require(op in ("intersection","difference","union"), "no periodic loft treatment")
        reverse = req["a"].get("kind")=="box"
        p,other = (req["b"],req["a"]) if reverse else (req["a"],req["b"])
        require(other.get("kind")=="box")
    elif req["kind"]=="box":
        return bowed.source(req)
    else:
        p,other = req,None
    require(p.get("kind") in ("extrude","revolve","loft") and len(p["profile"])==1
            and len(p["profile"][0])==1 and "spline" in p["profile"][0][0])
    curve,bound = section(p["profile"][0][0]["spline"])
    require(p["kind"]=="revolve")
    text = bowed.sector(p,curve,bound,other,op,reverse)
    verify(text,getattr(text,"tool",None))
    return text
