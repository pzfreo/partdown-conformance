"""Audit unscored original operand data without any compiler or STEP input."""
from collections import Counter
from itertools import combinations
from math import comb, hypot
import json
import sys


def largest_error(rows, knots):
    greville = [sum(knots[i+1:i+4])/3 for i in range(len(knots)-4)]
    assert greville[0] == 0 and greville[-1] == 1
    return max(abs(x-((1-u)*row[0]+u*row[-1]))
               for row in rows for u,x in zip(greville,row,strict=True))


def visit(p):
    if p["kind"] == "boolean":
        yield from visit(p["a"])
        yield from visit(p["b"])
    if p["kind"] == "slab":
        net = p["heights"]
        a = largest_error(net,p["knots_v"])
        b = largest_error(zip(*net),p["knots_u"])
        if min(a,b) < 1e-10:
            assert net == [[n]*4 for n in [3,3,3,7,7,7]]
            assert p["knots_u"] == [0]*4+[.5,.5]+[1]*4
            yield "cubic ridge",max(a,b)
        else:
            yield "two curved directions",min(a,b)
    if p["kind"] == "sweep_path":
        assert p["path"]["degree"] == 3
        a,b,c,d = p["path"]["ctrl"][:4]
        u,v,w = [[x-y for x,y in zip(q,a)] for q in (b,c,d)]
        volume = sum(u[j]*(v[j-2]*w[j-1]-v[j-1]*w[j-2]) for j in range(3))
        if abs(volume) > 1e-10:
            yield "space path",abs(volume)
        else:
            assert all(x == y == 0 for x,y,z in p["path"]["ctrl"])
    for ring in p.get("profile",[]):
        for edge in ring:
            if "spline" not in edge:
                continue
            s = edge["spline"]
            c,d,k = s["ctrl"],s["degree"],s["knots"]
            assert d in (3,5) and c[:d]==c[-d:] and k==list(range(len(c)+d+1))
            for j in range(len(c)-d):
                points = c[j:j+d+1]
                area = max(abs((b[0]-a[0])*(r[1]-a[1])-(b[1]-a[1])*(r[0]-a[0]))
                           for a,b,r in combinations(points,3))
                assert area > 1e-10
                v = [sum((-1)**(d-i)*comb(d,i)*p[t] for i,p in enumerate(points))
                     for t in (0,1)]
                yield f"periodic degree {d}",hypot(*v)


if __name__ == "__main__":
    counts = Counter()
    cases = Counter()
    least = {}
    for line in sys.stdin:
        case,raw = line.split(" ",1)
        labels = set()
        for label,value in visit(json.loads(raw)):
            counts[label] += 1
            labels.add(label)
            least[label] = min(value,least.get(label,value))
        cases.update(labels)
    for label in sorted(counts):
        print(label,cases[label],counts[label],least[label])
