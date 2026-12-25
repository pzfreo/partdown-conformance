"""Test every polynomial cell for an open family of straight rulings."""
import csv
from fractions import Fraction as F
from functools import lru_cache
import json
import sys


@lru_cache(None)
def basis(knots,cell):
    """Power coefficients on one open knot interval by Cox-de Boor recursion."""
    polynomials = [[int(i==cell)] for i in range(len(knots)-1)]
    for d in range(1,4):
        next_level = []
        for i in range(len(polynomials)-1):
            p = [F(0)]*(d+1)
            for j,left,right in ((i,knots[i],knots[i+d]),
                                 (i+1,knots[i+d+1],knots[i+1])):
                if right==left:
                    continue
                for n,c in enumerate(polynomials[j]):
                    p[n] -= left*c/(right-left)
                    p[n+1] += F(c)/(right-left)
            next_level.append(p)
        polynomials = next_level
    assert list(map(sum,zip(*polynomials)))==[1,0,0,0]
    return polynomials


def cells(k):
    knots = tuple(map(F,k))
    for i,(a,b) in enumerate(zip(knots,knots[1:])):
        if a<b:
            yield basis(knots,i)


def coefficients(u,v,net):
    return [[sum(a*b*h for a,row in zip(x,net,strict=True) if a
                  for b,h in zip(y,row,strict=True) if b)
              for y in zip(*v)] for x in zip(*u)]


def rank_test(power):
    def z(i,j):
        return power[i][j] if max(i,j)<=3 else 0

    pivots = {}
    for i in range(4):
        for j in range(4):
            row = [(i+2)*(i+1)*z(i+2,j),2*(i+1)*(j+1)*z(i+1,j+1),
                   (j+2)*(j+1)*z(i,j+2)]
            add_row(pivots,row)
    if len(pivots)==3:
        return "full"
    if len(pivots)==2:
        a,b = pivots.values()
        x,y,w = [a[j-2]*b[j-1]-a[j-1]*b[j-2] for j in range(3)]
        if x*w!=y*y:
            return "rank2"
    if all(not any(row[1:]) for row in pivots.values()):
        return "along_v"
    return "undecided"


def add_row(pivots,row):
    for k,c in enumerate(row):
        if not c:
            continue
        if k not in pivots:
            pivots[k] = [F(t)/c for t in row]
            return
        row[:] = [t-c*b for t,b in zip(row,pivots[k])]


def motion_rank(power,size):
    # Polynomial identity on any open subset implies equality on the
    # complete extension. A 7 by 7 grid is unisolvent for bidegree (6,6).
    w,h = map(F,size)
    pivots = {}
    for u in range(7):
        for v in range(7):
            z = dx = dy = F(0)
            for i,row in enumerate(power):
                for j,c in enumerate(row):
                    z += c*u**i*v**j
                    if i:
                        dx += i*c*u**(i-1)*v**j/w
                    if j:
                        dy += j*c*u**i*v**(j-1)/h
            x,y = u*w,v*h
            add_row(pivots,[-dx,-dy,1,y+z*dy,-x-z*dx,y*dx-x*dy])
            if len(pivots)==6:
                return 6
    return len(pivots)


def slabs(p):
    if p["kind"]=="boolean":
        yield from slabs(p["a"])
        yield from slabs(p["b"])
    if p["kind"]=="slab":
        yield p


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    rows = []
    for line in sys.stdin:
        case,raw = line.split(" ",1)
        for p in slabs(json.loads(raw)):
            net = [list(map(F,row)) for row in p["heights"]]
            polys = [coefficients(u,v,net) for u in cells(p["knots_u"])
                     for v in cells(p["knots_v"])]
            tests = [rank_test(poly) for poly in polys]
            rows.append((case,*[tests.count(k) for k in ("full","rank2","along_v","undecided")],
                         min(motion_rank(poly,p["size"]) for poly in polys)))
    out = csv.writer(sys.stdout,lineterminator="\n")
    out.writerow(["id","rank_three","rank_two_excluded","linear_in_v","undecided","min_motion_rank"])
    out.writerows(sorted(rows))
