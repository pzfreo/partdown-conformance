"""Verify exported cubic boundaries of the independent radius-four prism."""
from math import cos, dist, pi, sin
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"observed"), str(ROOT/"suite")]
import worker
from families.cubic import coefficients, section


def polar(poly,u,v,w):
    return tuple(a+b*(u+v+w)/3+c*(u*v+u*w+v*w)/3+d*u*v*w
                 for a,b,c,d in zip(*poly))


def main(step):
    p = [(4*cos(i*pi/4),4*sin(i*pi/4)) for i in range(8)]
    p += p[:3]
    path,_ = section(dict(degree=3,ctrl=p,knots=list(range(15))))
    assert path in Path(__file__).with_name("ring.part").read_text()
    spans = [coefficients(*p[i:i+4]) for i in range(8)]
    area = sum(a[0]*b[1]*j/(i+j) for poly in spans
               for i,a in enumerate(poly) for j,b in enumerate(poly) if j)
    print("predicted volume",2*area)
    text = step.read_text()
    points = {n:tuple(map(float,coords.split(","))) for n,coords in
              re.findall(r"(#\d+)=CARTESIAN_POINT\('',\(([^)]+)\)\);",text)}
    pattern = (r"B_SPLINE_CURVE_WITH_KNOTS\('',3,\(([^)]+)\),"
               r"\.UNSPECIFIED\.,\.F\.,\.F\.,\(4,1,1,4\),\(([^)]+)\)")
    verified = set()
    for refs,values in re.findall(pattern,text):
        q = [points[key] for key in refs.split(",")]
        if len(q[0])!=3 or any(x[2]!=0 for x in q):
            continue
        k = list(map(float,values.split(",")))
        assert len(q)==6 and len(k)==4 and k[0]==0<k[1]<k[2]<k[3]
        knots = [0]*4+[k[1]/k[3],k[2]/k[3]]+[1]*4
        i, = [j for j,poly in enumerate(spans) if dist(q[0][:2],poly[0])<1e-12]
        for n,x in enumerate(q,1):
            assert dist(x[:2],polar(spans[i],*knots[n:n+3])) < 1e-12
        verified.add(i)
    assert verified == set(range(8))
    print(len(verified),"bottom spans verified")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main(Path(sys.argv[1]))
