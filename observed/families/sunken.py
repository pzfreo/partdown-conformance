"""Heal elliptic side trims and intersect independent post and wall rounds."""
from math import asin, cos, dist, pi, sin, sqrt

from families import near_edges, oval_edges
from families.contacts import append
from families.followup import EPS, require
from families.pivot import path
from rounds import sweep
from solids import local
from translate import num, place, vec
from worker import append_cut, rules, source, validate

OVAL = "ellipse(10,6,center:[0,0])"


def check(text):
    if "ellipse(" in text:
        line = "    r0_0 = "+OVAL+"\n"
        assert text.count(line)==1
        validate(text.replace(line,""))
    else:
        near_edges.check(text)


def ellipse(p, points=None):
    edges, = p["profile"]
    closing, top, bottom = edges
    require(p["height"]==6 and dist(closing["line"][0],[4,-1.8])<EPS
            and dist(closing["line"][1],[4,1.8])<EPS)
    oval_edges.conic(top,[4,1.8],[-5,9],[-5,0],sqrt(.1))
    oval_edges.conic(bottom,[-5,0],[-5,-9],[4,-1.8],sqrt(.1))
    if points is None:
        return sweep(p,(OVAL,"&",rules.rect(10,8,-1,0)))
    point, = points
    x,y,z = local(p,point)
    require(abs(x-4)<EPS and abs(y)<1.8 and 0<z<6)
    return sweep(p,OVAL)


def junction(stock,feature):
    hole = stock["op"] == "difference"
    rod = stock["b"]
    require(rod["kind"]=="cylinder" and rod["radius"]==2)
    f = rod["frame"]
    _,s,c = f["z"]
    t = s/c
    require(dist(f["z"],[0,s,c])<EPS and c>.98
            and dist(f["origin"],[0,-1/c-t,-1])<EPS)
    front,left,right = feature["points"]
    r = feature["size"]
    require(feature["act"]=="fillet" and r==.8 and dist(front,[0,-3/c,0])<EPS
            and 4<=right[0]<=8 and dist(left,[-right[0],0,0])<EPS
            and dist(right,[right[0],0,0])<EPS)
    if hole:
        wall = stock["a"]
        base = dict(kind="box",size=[20,16,6],frame=dict(
            origin=[-10,-10,0],x=[1,0,0],y=[0,1,0],z=[0,0,1]))
        vertices = [[-10,0],[0,0],[6*t,6],[-10,6]]
        require(abs(rod["height"]-8/c)<EPS)
    else:
        require(stock["op"]==stock["a"]["op"]=="union")
        base,wall = stock["a"]["a"],stock["a"]["b"]
        require(base["size"]==[20,16,3] and base["frame"]["origin"]==[-10,-10,-3])
        w = 3/c
        vertices = [[-t,-1],[w-t,-1],[10*t+w,10],[10*t,10]]
    g = wall["frame"]
    require(wall["height"]==20 and g==dict(origin=[-10,0,0],x=[0,1,0],y=[0,0,1],z=[1,0,0]))
    edges, = wall["profile"]
    require(len(edges)==4 and all(dist(e["line"][0],v)<EPS for e,v in zip(edges,vertices)))
    text = source(dict(stock,a=base))
    text = text[:-2]+f"  finish = fillet(edges(near: {vec(front)}),{num(r)})\n}}\n"
    d = r*(1-s)/c
    angle = -pi/4-asin(s)/2
    first = [-d,0]
    arc = [s*d,c*d,-d+r*cos(angle),r+r*sin(angle)]
    plane = place(g["origin"],g["z"],g["x"])
    if hole:
        mask = path(first,arc,[7*t,7],[8,7],[8,-1],[-d,-1])
        return append_cut(text,plane,mask,20,-20)
    wall_round = path(first,arc,[10*t,10],[10*t+w,10],[w,0])
    return append(text,plane,wall_round,"extrude({plan},20)")


def render(req):
    if req.get("action")=="delete_faces":
        text = ellipse(req["a"],req["points"])
    elif req.get("kind")=="extrude" and "conic" in req["profile"][0][1]:
        text = ellipse(req)
    elif req.get("op")=="fillet":
        text = junction(req["a"],req["feature"])
    else:
        text = source(req)
    check(text)
    return text
