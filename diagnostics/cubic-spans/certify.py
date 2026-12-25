"""Certify obstructions to four through-points per whole uniform cubic span."""
from collections import Counter
import csv
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement
import json
import sys


def loops(shape):
    if shape["kind"]=="boolean":
        yield from loops(shape["a"])
        yield from loops(shape["b"])
    for loop in shape.get("profile",[]):
        for edge in loop:
            s = edge.get("spline")
            if s and s["degree"]==3:
                p = s["ctrl"]
                assert p[:3]==p[-3:] and s["knots"]==list(range(len(p)+4))
                yield [tuple(map(Fraction,q)) for q in p]


def same_sign(values):
    v = list(values)
    return min(v)>0 or max(v)<0


def add(*vs):
    return tuple(map(sum,zip(*vs)))


def obstruction(points):
    scale = max(x.denominator for p in points for x in p)
    coefficients = []
    for row in zip(*points):
        a,b,c,d = [int(x*scale) for x in row]
        coefficients.append((3*(c-a),3*(a-2*b+c),-a+3*b-3*c+d))

    @lru_cache(None)
    def divided(s):
        a,b,c,h = s
        return sum((y*h+z*(a+b+c))*
                   (2*x*h*h+y*h*(a+2*b+c)+z*(a*a+a*b+2*b*b+b*c+c*c))
                   for x,y,z in coefficients)

    def polar(a,b,c):
        return (divided(add(a,b,c))-divided(add(a,b))-divided(add(a,c))
                -divided(add(b,c))+divided(a)+divided(b)+divided(c))

    def excludes_zero(vertices):
        return same_sign(polar(*v) for v in combinations_with_replacement(vertices,3))

    ordered = [(0,0,0,1),(0,0,1,1),(0,1,1,1),(1,1,1,1)]
    if excludes_zero(ordered):
        return "value"
    axes = [(1,0,0,0),(0,1,0,0),(0,0,1,0)]
    if same_sign(polar(a,b,c) for a,b in combinations_with_replacement(ordered,2)
                 for c in axes):
        return "gradient"

    def exclude_triangle(vertices,h):
        if (excludes_zero([(0,a,b,h) for a,b in vertices]) or
                excludes_zero([(a,b,h,h) for a,b in vertices])):
            return True
        if h==32:
            return False
        x,y,z = vertices
        a,b,c = add(x,y),add(y,z),add(z,x)
        children = [(add(x,x),a,c),(a,add(y,y),b),(c,b,add(z,z)),(a,b,c)]
        return all(exclude_triangle(child,2*h) for child in children)

    if exclude_triangle([(0,0),(0,1),(1,1)],1):
        return "endpoints"
    return "undecided"


def main():
    rows = []
    for line in sys.stdin:
        name,raw = line.split(" ",1)
        for index,p in enumerate(loops(json.loads(raw))):
            counts = Counter(obstruction(p[j:j+4]) for j in range(len(p)-3))
            rows.append((name,index,*[counts[k] for k in
                         ("value","gradient","endpoints","undecided")]))
    out = csv.writer(sys.stdout,lineterminator="\n")
    out.writerow(["id","loop","value","gradient","endpoints","undecided"])
    out.writerows(sorted(rows))
    print(len({r[0] for r in rows}),"IDs,",len({r[0] for r in rows if any(r[2:5])}),
          "with a certified obstruction",file=sys.stderr)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
