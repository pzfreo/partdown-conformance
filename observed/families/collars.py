"""Interpolate exact circular stations and round only between stations."""
from itertools import product
from math import dist, hypot, tau
import re

from families import imported
from families.contacts import AXES
from families.followup import add_tool, require
from families.near_edges import NUMBER
from translate import num, vec
from worker import Program, rules, source, validate


def slope(a,b):
    return [(y-x)/(b[0]-a[0]) for x,y in zip(a[1:],b[1:])]


def clearance(path):
    speeds = [slope(a,b) for a,b in zip(path,path[1:])]
    return min(abs(u[2]-v[2])-dist(u[:2],v[:2]) for u,v in zip(speeds,speeds[1:]))


def extra(seq):
    # A free slope through one station allows a smooth reversal even
    # when the displacement of its centre dominates the change in radius.
    for j in range(1,len(seq)-1):
        a,b,c = seq[j-1:j+2]
        for t in (.2,.3,.4):
            left,right = t*(a[0]-b[0]),t*(c[0]-b[0])
            for gain in (.25,-.25,.5,-.5,.75,-.75,1.,-1.):
                v = slope(a,c)
                v[-1] += gain
                path = []
                for dz,rest in ((left,seq[:j][::-1]),(right,seq[j+1:])):
                    path.append([b[0]+dz]+[x+dz*y for x,y in zip(b[1:],v)])
                    for here,nxt in zip(rest,rest[1:]):
                        dz = t*(nxt[0]-here[0])
                        d = slope(path[-1],here)
                        path.append([here[0]+dz]+[x+dz*y for x,y in zip(here[1:],d)])
                    path.append(rest[-1])
                yield sorted(path)


def interpolate(stations):
    # Extend through a prescribed station to a break strictly between
    # stations. Traversing in either direction gives the same constraints.
    solutions = []
    for seq in (stations,stations[::-1]):
        for fractions in product((.2,.3,.4),repeat=len(seq)-2):
            path = [seq[0]]
            for a,b,t in zip(seq[1:],seq[2:],fractions):
                dz = t*(b[0]-a[0])
                d = slope(path[-1],a)
                path.append([a[0]+dz]+[x+dz*v for x,v in zip(a[1:],d)])
            path.append(seq[-1])
            path.sort()
            if min(p[3] for p in path)<.6:
                continue
            gap = min(abs(a[0]-b[0]) for a in path[1:-1] for b in stations)
            margin = clearance(path)
            if margin>.04:
                solutions.append((min(margin,.4)*gap,path,gap))
    if not solutions:
        for path in extra(stations):
            gap = min(abs(a[0]-b[0]) for a in path[1:-1] for b in stations)
            margin = clearance(path)
            if margin>.04 and min(p[3] for p in path)>.6:
                solutions.append((min(margin,.4)*gap,path,gap))
    require(solutions,"no uniformly convex or concave joins between stations")
    _,path,gap = max(solutions)
    for p in stations[1:-1]:
        (a,b), = [(a,b) for a,b in zip(path,path[1:]) if a[0]<p[0]<b[0]]
        require(dist(p[1:],[x+(p[0]-a[0])*v for x,v in zip(a[1:],slope(a,b))])<1e-12)
    return path,min(.3,gap/3,min(p[3] for p in path)/5)


def recipe(p):
    stations = []
    for h,profile in zip(p["heights"],p["profiles"],strict=True):
        (edge,), = profile
        c = edge["arc"]
        require(c["radius"]>0 and c["sweep"]==tau)
        stations.append([h,*c["center"],c["radius"]])
    require(3<=len(stations)<=5 and stations[0][0]==0)
    require(all(a[0]<b[0] for a,b in zip(stations,stations[1:])))
    return interpolate(stations)


def tool_body(path,rho,reach):
    # A positive tool serves box minus loft. Its complement clips
    # either a covering box or the actual intersection operand.
    start = int(reach is not None)
    if start:
        lines = source(imported.box(dict(AXES,origin=[0,0,0]),reach)).splitlines()[:-1]
    else:
        lines = ['partdown 2','part "Rounded transition" {']
    for i,(z,x,y,r) in enumerate(path,start):
        lines.extend(rules.sketch(i,"xy",z,rules.circle(r,x,y)))
    plans = ",".join(f"plan{i}" for i in range(start,start+len(path)))
    op = "cut(loft: " if start else "loft("
    lines.append(f"  transition = {op}[{plans}])")
    for i,(z,x,y,r) in enumerate(path[1:-1],1):
        point = vec([x+r,y,z])
        lines.append(f"  join{i} = fillet(edges(near: {point}),{num(rho)})")
    return "\n".join([*lines,"}",""])


def check(text,tool=None):
    def checked(t):
        if "  transition = " not in t:
            validate(t)
            return
        head,tail = t.split("  transition = ")
        start = int(tail.startswith("cut(loft: "))
        n = head.count("  sketch ")-start
        assert 3<=n<=6 and head.count(" on xy(")>=n
        op = "cut(loft: " if start else "loft("
        plans = ",".join(f"plan{i}" for i in range(start,start+n))
        first,*joins,end = tail.splitlines()
        assert first==op+"["+plans+"])" and end=="}" and len(joins)==n-2
        point = ",".join([NUMBER]*3)
        for i,line in enumerate(joins,1):
            m = re.fullmatch(fr"  join{i} = fillet\(edges\(near: \[{point}\]\),({NUMBER})\)",line)
            assert m and float(m[1])>0
        validate(head+"}\n")
    imported.check(text,tool,checked)


def render(req):
    op = req.get("op")
    if req.get("kind")=="through":
        p,q,reverse = req,None,False
    elif op in ("intersection","difference","union"):
        reverse = req["b"]["kind"]=="through"
        p,q = (req["b"],req["a"]) if reverse else (req["a"],req["b"])
        require(p["kind"]=="through" and q["kind"]=="box")
    else:
        text = source(req)
        check(text)
        return text
    path,rho = recipe(p)
    reach = max(abs(z)+hypot(x,y)+r for z,x,y,r in path)+2
    if reverse and op=="difference":
        stock = q
        tool = tool_body(path,rho,None)
    else:
        stock = imported.box(p["frame"],reach)
        if op=="intersection":
            stock = q
            reach += dist(p["frame"]["origin"],q["frame"]["origin"])+sum(q["size"])
        tool = tool_body(path,rho,2*reach)
    text = imported.attach(source(stock),p,tool)
    if op=="union" or (op=="difference" and not reverse):
        text = add_tool(text,q,op=="difference")
    check(text,tool)
    return Program(text,tool)
