"""Compare the knot-sample chords of exact uniform cubic profiles."""
import csv
from fractions import Fraction
import json
from math import dist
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
            yield [[(x+4*y+z)/6 for x,y,z in zip(a,b,c)]
                   for a,b,c in zip(p,p[1:],p[2:])]


def control():
    # With parameter u=t-8, x = 6 + u (229-u²)/220 and y = 4(64-u²)/55.
    # The integrand y dx/du is even, with coefficients below.
    return 4*sum(Fraction(4*c*8**(i+1),55*220*(i+1))
                 for i,c in [(0,64*229),(2,-229-192),(4,3)])


if __name__=="__main__":
    rows = []
    for line in sys.stdin:
        case,raw = line.split(" ",1)
        for index,points in enumerate(loops(json.loads(raw))):
            chords = [dist(p,q) for p,q in zip(points,points[1:])]
            assert points[0]==points[-1] and min(chords)>0
            rows.append((case,index,len(chords),min(chords),max(chords)))
    report = csv.writer(sys.stdout,lineterminator="\n")
    report.writerow(["id","profile","spans","shortest_mm","longest_mm"])
    report.writerows(sorted(rows))
    unequal = [(i,b-a) for i,j,n,a,b in rows if b-a>1e-10]
    print(len({r[0] for r in rows}),"IDs,",len({i for i,d in unequal}),"unequal,",
          min(d for i,d in unequal),"minimum spread. Control volume",
          control(),float(control()),file=sys.stderr)
