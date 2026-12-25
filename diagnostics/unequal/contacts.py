"""Numerical screen for parallel or concurrent chamfer rulings, no compiler."""
import csv
import json
from math import cos, dist, hypot, sin
import sys


def dot(a, b):
    return sum(x*y for x,y in zip(a,b))


def step(p, s, v):
    return [x+s*y for x,y in zip(p,v)]


def unit(v):
    return [x/hypot(*v) for x in v]


def perp(a, b):
    return unit([a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3)])


def field(body, p):
    """Zero set and outward gradient for the active support."""
    f = body["frame"]
    v = step(p,-1,f["origin"])
    z = f["z"]
    h = dot(z,v)
    k = body["kind"]
    if k == "box":
        assert all(0 < dot(v,f[j]) < size for j,size in zip("xy",body["size"]))
        return h-body["size"][2], z
    if k == "sphere":
        return hypot(*v)-body["radius"], unit(v)
    radial = step(v,-h,z)
    rho = hypot(*radial)
    u = unit(radial)
    if k == "torus":
        d = step(v,-body["major"],u)
        return hypot(*d)-body["minor"], unit(d)
    assert 0 < h < body["height"]
    if k == "cylinder":
        return rho-body["radius"], u
    assert k == "cone"
    m = (body["top"]-body["bottom"])/body["height"]
    return (rho-body["bottom"]-m*h)/hypot(1,m), unit(step(u,-m,z))


def next_point(a,b,p,length):
    q = step(p,length,perp(field(a,p)[1],field(b,p)[1]))
    # Resolve the residual in the span of the two normals.
    for _ in range(10):
        x,u = field(a,q)
        y,v = field(b,q)
        c = dot(u,v)
        q = step(step(q,(c*y-x)/(1-c*c),u),(c*x-y)/(1-c*c),v)
    assert abs(field(a,q)[0])+abs(field(b,q)[0]) < 1e-11
    assert length*0.9 < dist(p,q) < length*1.1
    return q


def contact(body,other,q,r,sign):
    n = field(body,q)[1]
    m = field(other,q)[1]
    along = unit(step(m,-dot(m,n),n))

    def point(t):
        return step(step(q,r*sin(t),n),sign*r*cos(t),along)

    # On the circle of radius r in the normal section, find the local
    # root on the retained half of the face.
    lo,hi = -0.7,0.7
    assert field(body,point(lo))[0] < 0 < field(body,point(hi))[0]
    for _ in range(55):
        mid = (lo+hi)/2
        if field(body,point(mid))[0] < 0:
            lo = mid
        else:
            hi = mid
    p = point(mid)
    assert sign*field(other,p)[0] > 0
    assert abs(field(body,p)[0])+abs(dist(p,q)-r) < 1e-11
    return p


def screen(line):
    i,act,d,e,tail = line.split(" ",4)
    points,stock = tail.split(" {")
    q,face = json.loads(points)
    shape = json.loads("{"+stock)
    a,b = shape["a"],shape["b"]
    assert act == "ChamferTwo" and shape["op"] in ("union","difference")
    assert abs(field(a,face)[0]) < 1e-10
    assert max(abs(field(s,q)[0]) for s in (a,b)) < 1e-10
    r = float(d)
    t, = json.loads(e)
    assert r == 2*t > 0

    def segment(p):
        start = contact(a,b,p,r,1)
        end = contact(b,a,p,t,1 if shape["op"]=="union" else -1)
        return start,unit(step(end,-1,start))

    p,u = segment(q)
    separations = []
    for fraction in (0.1,0.2,0.3):
        w,v = segment(next_point(a,b,q,t*fraction))
        separations.append(abs(dot(step(w,-1,p),perp(u,v))))
    return i,shape["op"],a["kind"],b["kind"],r,t,format(max(separations),".9g")


if __name__ == "__main__":
    rows = sorted(screen(line) for line in sys.stdin)
    assert len(rows)==len({row[0] for row in rows})==14
    out = csv.writer(sys.stdout,lineterminator="\n")
    out.writerow(["id","operation","first","second","first_mm","second_mm","max_line_gap_mm"])
    out.writerows(rows)
