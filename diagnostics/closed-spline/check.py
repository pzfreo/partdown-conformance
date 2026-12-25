"""Compare the knot-sample chords of exact uniform cubic profiles."""
import csv
from fractions import Fraction
import json
from math import isqrt
import sys


def loops(shape):
    if shape["kind"] == "boolean":
        yield from loops(shape["a"])
        yield from loops(shape["b"])
    for ring in shape.get("profile", []):
        for edge in ring:
            s = edge.get("spline")
            if not s or s["degree"] != 3:
                continue
            p = s["ctrl"]
            assert p[:3]==p[-3:] and s["knots"]==list(range(len(p)+4))
            yield [tuple(map(Fraction,q)) for q in p]


def minus(a,b):
    return tuple(x-y for x,y in zip(a,b))


def product(a,b):
    return sum(x*y for x,y in zip(a,b))


def det(a,b):
    return a[0]*b[1]-a[1]*b[0]


SCALE = 10**12


def lower(a,b):
    v = minus(a,b)
    return isqrt(int(product(v,v)*SCALE**2))


def bounds(p):
    # All polynomial tests on the exact rational values of the supplied doubles.
    intervals = []
    thirds = []
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        t = tuple(-x+3*y-3*z+w for x,y,z,w in zip(a,b,c,d))
        assert any(t)
        thirds.append(t)
        start = tuple((x+4*y+z)/6 for x,y,z in zip(a,b,c))
        end = tuple((x+4*y+z)/6 for x,y,z in zip(b,c,d))
        q = tuple((2*x+y)/3 for x,y in zip(b,c))
        r = tuple((x+2*y)/3 for x,y in zip(b,c))
        segments = [(start,q),(q,r),(r,end)]
        assert all(product(minus(v,u),minus(end,start))>0 for u,v in segments)
        assert any(det(minus(v,u),minus(end,start)) for u,v in segments)
        intervals.append((lower(start,end),sum(lower(u,v)+1 for u,v in segments)))
    assert all(u!=v for u,v in zip(thirds,thirds[1:]+thirds[:1]))
    return intervals


def control():
    # With parameter u=t-8, x = 6 + u (229-u²)/220 and y = 4(64-u²)/55.
    # The integrand y dx/du is even, with coefficients below.
    return 4*sum(Fraction(4*c*8**(i+1),55*220*(i+1))
                 for i,c in [(0,64*229),(2,-229-192),(4,3)])


if __name__=="__main__":
    rows = []
    for line in sys.stdin:
        case,raw = line.split(" ",1)
        for index,p in enumerate(loops(json.loads(raw))):
            spans = bounds(p)
            lo,hi = zip(*spans)
            rows.append((case,index,len(spans),min(lo),max(lo),min(hi)))
    report = csv.writer(sys.stdout,lineterminator="\n")
    report.writerow(["id","profile","spans","shortest_chord_floor_mm",
                     "longest_chord_floor_mm","least_polygon_upper_mm"])
    for case,index,n,a,b,c in sorted(rows):
        report.writerow([case,index,n,*[f"{x//SCALE}.{x%SCALE:012d}" for x in (a,b,c)]])
    unequal = [(i,b-c) for i,j,n,a,b,c in rows if b>c]
    print(len({r[0] for r in rows}),"IDs,",len({i for i,d in unequal}),"incompatible,",
          min(d for i,d in unequal)/SCALE,"minimum separation. Control volume",
          control(),float(control()),file=sys.stderr)
