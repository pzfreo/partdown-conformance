"""Placed end-rim fillets, as in the public tank and paired-rim examples."""
from math import cos, dist, pi, sin
import re

from families.contacts import append
from families.extensions import compact, contains
from families.followup import require
from families.models import all_edges
from families.pivot import path
from rounds import sweep
from solids import local
from translate import num
from worker import place, rules, validate


def validate_finish(text):
    if "fillet(" not in text:
        return validate(text)
    before, tail = text.split("  finish = ")
    finish, after = ("  finish = "+tail).split("\n",1)
    assert after.endswith("}\n")
    assert before.count("  sketch ") == before.count(" = extrude(plan0,") == 1
    m = re.fullmatch(r"  finish = fillet\(edges\((body0.start \+ )?body0.end,body0.sides\),([0-9.]+)\)", finish)
    assert m and float(m[2]) > 0
    validate(before+after)


def band(p, f):
    # Swell the inset polygon by a disc, then roll both cap boundaries.
    # At either end the residual swelling at depth t is sqrt(t(2r-t)).
    all_edges(p, f)
    edges, = p["profile"]
    points = [e["line"][0] for e in edges]
    r = f["size"]
    arcs = []
    for i,q in enumerate(points):
        a,b = points[i-1],points[(i+1)%len(points)]
        u,v = ([(x-y)/dist(t,q) for x,y in zip(t,q)] for t in (a,b))
        cosine = sum(x*y for x,y in zip(u,v))
        k = r / abs(u[0]*v[1]-u[1]*v[0])
        center = [z+k*(x+y) for z,x,y in zip(q,u,v)]
        start,end = [[z+k*(1+cosine)*x for x,z in zip(t,q)] for t in (u,v)]
        mid = [z+r*(x-z)/dist(center,q) for x,z in zip(q,center)]
        arcs.append((start,end+mid))
    return sweep(p,path(*(step for pair in arcs for step in pair)))


def top_loop(p,edges,point):
    x,y,z = local(p,point)
    require(abs(z-p["height"]) < 1e-8 and sum(contains(e,[x,y]) for e in edges)==1)
    if "line" in edges[0]:
        edges = edges[1:]+edges[:1]
    require(len(edges)%2==0)
    for i in range(0,len(edges),2):
        require("arc" in edges[i] and "line" in edges[i+1])
        arc = edges[i]["arc"]
        require(0 < arc["sweep"] < pi)
        for k,line in enumerate((edges[i-1]["line"],edges[i+1]["line"])):
            a = arc["start"]+k*arc["sweep"]
            radial = [cos(a),sin(a)]
            xy = [q+arc["radius"]*u for q,u in zip(arc["center"],radial)]
            require(dist(xy,line[1-k]) < 1e-8)
            tangent = [(v-u)/dist(*line) for u,v in zip(*line)]
            require(dist(tangent,[-sin(a),cos(a)]) < 1e-8)


def render(req):
    if req.get("op") == "difference" and req["b"].get("kind")=="sphere":
        # Q4 subtracts the pivot neighbourhoods one at a time.
        ball = req["b"]
        center,r = ball["frame"]["origin"],ball["radius"]
        plane = place(center,[0,-1,0],[1,0,0])
        half = rules.arc([0,-r],[0,r],[r,0])
        result = append(render(req["a"]),plane,half,"cut({plan},axis:y,at:0)")
        validate_finish(result)
        return result
    if req.get("op") != "fillet":
        return compact(req)
    p,f = req["a"],req["feature"]
    require(p["kind"] == "extrude" and f["act"]=="fillet")
    edges, = p["profile"]
    if all("line" in e for e in edges):
        text = band(p,f)
        ends = "body0.start + body0.end"
    else:
        # A single top witness on the sole closed tangent boundary.
        point, = f["points"]
        top_loop(p,edges,point)
        text = compact(p)
        ends = "body0.end"
    result = text[:-2]+f"  finish = fillet(edges({ends},body0.sides),{num(f['size'])})\n}}\n"
    validate_finish(result)
    return result
