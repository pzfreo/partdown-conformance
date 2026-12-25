"""Certify local obstructions and look for feasible oblique span metrics."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/"diagnostics/cubic-spans"),str(ROOT/"observed")]
from certify import loops
from families.cubic import coefficients
from families.followup import Gap
from families.projected import metric


def det(a,b):
    return a[0]*b[1]-a[1]*b[0]


def screen(points):
    _,a,b,c=coefficients(*points)
    # Test with exact rational coefficients of the public binary input.
    x,y,z=det(a,b),det(a,c),det(b,c)
    if all(z*(x+k*y+k*(k-1)//2*z)<0 for k in range(4)):
        # Projected secants are in a common open half-plane.
        u,v,w,t=points
        chord=[h-p+3*(j-i) for p,i,j,h in zip(u,v,w,t)]
        controls=[(j-i for j,i in zip(w,u)),(j-i for j,i in zip(w,v)),
                  (j-i for j,i in zip(t,v))]
        assert all(sum(x*y for x,y in zip(edge,chord))>0 for edge in controls)
        return "excluded",0
    try:
        stretch,*_=metric([list(map(float,row)) for row in coefficients(*points)])
        return "candidate",stretch
    except Gap:
        return "undecided",0


def main():
    out=csv.writer(sys.stdout,lineterminator="\n")
    out.writerow(["id","loop","excluded","undecided","candidate","maximum_candidate_stretch"])
    summary=Counter()
    for line in sorted(sys.stdin):
        name,raw=line.split(" ",1)
        stats=Counter()
        for index,p in enumerate(loops(json.loads(raw))):
            result=[screen(p[j:j+4]) for j in range(len(p)-3)]
            counts=Counter(s for s,_ in result)
            stats.update(counts)
            out.writerow([name,index,counts["excluded"],counts["undecided"],counts["candidate"],
                          format(max(t for _,t in result),".8g")])
        if stats:
            summary[next(s for s in ("excluded","undecided","candidate") if stats[s])]+=1
    print(summary,file=sys.stderr)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
