"""Adjacent edges meeting at a pocket mouth, post foot or box corner."""
from families.contacts import section
from families.followup import EPS, require
from families.linear import box, profile
from solids import local
from worker import rules, source


def rim(p,first,second):
    base,tool = p["a"],p["b"]
    require(base["kind"]==tool["kind"]=="box" and
            all(base["frame"][k]==tool["frame"][k] for k in "xyz"))
    w,d,h = base["size"]
    a,b,height = tool["size"]
    x,y,z = local(base,tool["frame"]["origin"])
    fill = p["op"]=="union"
    require(fill and abs(z-h)<EPS or p["op"]=="difference" and 0<z<h<z+height)
    r = first["size"]
    require(0<r<min(x,y,w-x-a,d-y-b,height if fill else h-z))
    sign = 1 if fill else -1
    q,*more = first["points"]
    u,v,t = local(base,q)
    require(x<u<x+a and abs(v-y)+abs(t-h)<EPS)
    text = section(source(p),base,[x,y,h],(1,2),(-1,sign),a,profile(first),fill)
    if not second and not more:
        return text
    if not second:
        second = dict(first,points=more)
    q, = second["points"]
    u,v,t = local(base,q)
    s = second["size"]
    require(y<v<y+b and abs(u-x-a)+abs(t-h)<EPS and 0<s<=r)
    # Continue the second run across the corner, then undo its part
    # outside the first run's section, solely within the overhang.
    text = section(text,base,[x+a,y-r,h],(0,2),(1,sign),b+r,profile(second),fill)
    excess = (rules.rect(r,r,r/2,r/2),"-",profile(first))
    return section(text,base,[x+a,y,h],(1,2),(-1,sign),s,excess,not fill)


def render(req):
    if req.get("op") not in ("fillet","chamfer"):
        return source(req)
    p,first,second = req["a"],req["feature"],None
    if p.get("op") in ("fillet","chamfer"):
        p,first,second = p["a"],p["feature"],first
    if p.get("kind")=="box":
        return box(p,first,second)
    return rim(p,first,second)
