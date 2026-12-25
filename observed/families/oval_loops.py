"""Exact quarter-conic ellipses, circularly shifted lofts and pocket floors."""
from math import dist, sqrt
import re

from families.contacts import append
from families.extensions import contains
from families.followup import EPS, add_tool, require
from families.near_edges import NUMBER
from families.pivot import path
from families.separated import clip
from rounds import sweep
from solids import local, shifted
from translate import num, place
from worker import append_cut, source, validate

ELLIPSE = re.compile(r"    r[01]_0 = ellipse\((" + NUMBER + "),(" + NUMBER + r"),center:\[0,0\]\)\n")
FINISH = re.compile(r"  finish = fillet\(edges\((body0\.end,body0\.sides|body1\.floor,body1\.walls)\),(" + NUMBER + r")\)\n")


def check(text):
    # Check these two additional public forms separately. The ordinary
    # validator still checks the placed frames and remaining operations.
    if "  finish = " in text:
        finish, = FINISH.finditer(text)
        assert float(finish[2]) > 0
        before = text[:finish.start()]
        if finish[1].startswith("body0."):
            assert "ellipse(" in before and "body0 = extrude(plan0," in before
        else:
            assert "body1 = cut(plan1," in before and before.count("  sketch ")==2
        text = text[:finish.start()]+text[finish.end():]
    if "ellipse(" in text:
        oval, = ELLIPSE.finditer(text)
        assert min(float(oval[1]),float(oval[2])) > 0
        text = text[:oval.start()]+text[oval.end():]
    validate(text)


def axes(profile):
    loop, = profile
    require(len(loop)==4 and all("conic" in edge for edge in loop))
    arcs = [edge["conic"] for edge in loop]
    a,b = (max(q["a"][i] for q in arcs) for i in (0,1))
    require(a>0 and b>0)
    ends = [(a,0),(0,b),(-a,0),(0,-b)]
    first = min(range(4),key=lambda i:dist(ends[i],arcs[0]["a"]))
    for i,arc in enumerate(arcs):
        start,end = ends[(first+i)%4],ends[(first+i+1)%4]
        control = [x+y for x,y in zip(start,end)]
        require(dist(start,arc["a"])+dist(end,arc["b"])+dist(control,arc["apex"]) < EPS)
        require(arc["w"]==sqrt(0.5))
    return a,b


def prism(p):
    if p["kind"]=="through":
        levels = p["heights"]
        require(len(p["profiles"])==len(levels)>=2)
        require(all(u<v for u,v in zip(levels,levels[1:])))
        a,b = axes(p["profiles"][0])
        require(all(dist((a,b),axes(profile)) < EPS for profile in p["profiles"]))
        p = dict(shifted(p,[0,0,levels[0]]),height=levels[-1]-levels[0])
    else:
        a,b = axes(p["profile"])
    return p,a,b,"ellipse("+num(2*a)+","+num(2*b)+",center:[0,0])"


def build(req):
    op = req.get("op")
    if op=="difference" and req["b"].get("kind")=="sphere":
        # Q4 removes each component of a union of zones in sequence.
        ball = req["b"]
        r = ball["radius"]
        plane = place(ball["frame"]["origin"],[0,-1,0],[1,0,0])
        return append(build(req["a"]),plane,path([0,-r],[0,r,r,0]),"cut({plan},axis:y,at:0)")
    if op=="fillet":
        p,f = req["a"],req["feature"]
        point, = f["points"]
        r = f["size"]
        require(f["act"]=="fillet" and r>0)
        if p.get("op")=="difference":
            stock,tool = p["a"],p["b"]
            require(stock["kind"]=="box" and tool["kind"]=="extrude")
            x,y,z = local(tool,point)
            loop, = tool["profile"]
            require(abs(z)<EPS and sum(contains(edge,[x,y]) for edge in loop)==1)
            require(all(dist(stock["frame"][axis],tool["frame"][axis])<EPS for axis in "xyz"))
            floor = local(stock,tool["frame"]["origin"])[2]
            require(0 < floor < stock["size"][2] < floor+tool["height"])
            text = add_tool(source(stock),tool,True)
            edges = "body1.floor,body1.walls"
        else:
            _,a,b,_ = prism(p)
            x,y,z = local(p,point)
            require(abs(z-p["height"])+abs((x/a)**2+(y/b)**2-1)<EPS)
            require(r<min(a,b)**2/max(a,b) and r<p["height"])
            text = build(p)
            edges = "body0.end,body0.sides"
        return text[:-2]+"  finish = fillet(edges("+edges+"),"+num(r)+")\n}\n"
    if op in ("union","intersection","difference"):
        for i,j in (("a","b"),("b","a")):
            if req[i].get("kind")!="through":
                continue
            p,a,b,region = prism(req[i])
            other = req[j]
            require(other["kind"]=="box")
            f,h = p["frame"],p["height"]
            if op=="difference" and i=="b":
                return append_cut(source(other),place(f["origin"],f["z"],f["x"]),region,h,-h)
            text = sweep(p,region)
            if op=="intersection":
                reach = 4*(a+b+h+sum(other["size"])+dist(f["origin"],other["frame"]["origin"]))
                return clip(text,other,reach)
            return add_tool(text,other,op=="difference")
    if req.get("kind")=="through" or (req.get("kind")=="extrude" and "conic" in req["profile"][0][0]):
        p,_,_,region = prism(req)
        return sweep(p,region)
    return source(req)


def render(req):
    text = build(req)
    check(text)
    return text
