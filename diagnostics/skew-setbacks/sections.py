"""Measure the changing normal-section chord from analytic input faces only."""
import json
from math import dist, hypot, sqrt, cos, sin
from pathlib import Path


def add(p, u, k=1):
    return [x+k*y for x,y in zip(p,u)]


def dot(p, q):
    return sum(x*y for x,y in zip(p,q))


def unit(u):
    return [x/hypot(*u) for x in u]


def normal_plane(u, v):
    return unit([u[i-2]*v[i-1]-u[i-1]*v[i-2] for i in range(3)])


def surface(body, p):
    f = body['frame']
    z = f['z']
    v = add(p, f['origin'], -1)
    h = dot(v,z)
    kind = body['kind']
    if kind == 'box':
        return h-body['size'][2], z
    if kind == 'sphere':
        return hypot(*v)-body['radius'], unit(v)
    radial = add(v,z,-h)
    if kind == 'torus':
        v = add(v,unit(radial),-body['major'])
        return hypot(*v)-body['minor'], unit(v)
    if kind == 'cylinder':
        return hypot(*radial)-body['radius'], unit(radial)
    assert kind == 'cone'
    m = (body['top']-body['bottom'])/body['height']
    distance = (hypot(*radial)-body['bottom']-m*h)/hypot(1,m)
    return distance, unit(add(unit(radial),z,-m))


def advance(a, b, q):
    # Take a short tangent step and project back to both faces.
    t = normal_plane(surface(a,q)[1],surface(b,q)[1])
    p = add(q,t,0.25)
    for _ in range(8):
        x,u = surface(a,p)
        y,v = surface(b,p)
        c = dot(u,v)
        p = add(add(p,u,(c*y-x)/(1-c*c)),v,(c*x-y)/(1-c*c))
    assert 0.24 < dist(q,p) < 0.26
    return p


def contact(body, other, q, d, side):
    n = surface(body,q)[1]
    m = surface(other,q)[1]
    u = unit(add(m,n,-dot(n,m)))
    # Parameterize the exact chord circle. Bisect the nearby face crossing.
    def point(angle):
        return add(add(q,u,side*d*cos(angle)),n,d*sin(angle))
    lo,hi = -0.7,0.7
    assert surface(body,point(lo))[0] < 0 < surface(body,point(hi))[0]
    for _ in range(55):
        mid = (lo+hi)/2
        if surface(body,point(mid))[0] < 0:
            lo = mid
        else:
            hi = mid
    p = point(mid)
    assert abs(surface(body,p)[0]) < 1e-10 and abs(dist(p,q)-d) < 1e-10
    assert side*surface(other,p)[0] > 0
    return p


def chord(a,b,q,d,e,op):
    assert max(abs(surface(s,q)[0]) for s in (a,b)) < 1e-9
    assert op in ('union','difference')
    return dist(contact(a,b,q,d,1),contact(b,a,q,e,1 if op=='union' else -1))


if __name__ == '__main__':
    rows = Path(__file__).with_name('inputs.jsonl').read_text().splitlines()
    assert len(rows) == 14
    for row in rows:
        name,q,d,e,ab = json.loads(row)
        a,b = ab['a'],ab['b']
        p = advance(a,b,q)
        x,y = [chord(a,b,r,d,e,ab['op']) for r in (q,p)]
        print(name, f'{x:.9f}', f'{y:.9f}')
        assert abs(x-y) > 1e-7
