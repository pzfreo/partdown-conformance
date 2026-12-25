"""Integrate planar boundary arcs and conical countersinks without a CAD kernel."""
from math import atan2, dist, fsum, pi, sin, sqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"observed"),str(ROOT/"suite")]
from exchange.plate import read


def section(loop):
    if isinstance(loop, tuple):
        _, r = loop
        return pi*r*r, 2*pi*r
    areas, lengths = [], []
    for (a,m),(b,_) in zip(loop,loop[1:]+loop[:1]):
        areas.append((a[0]*b[1]-b[0]*a[1])/2)
        if m is None:
            lengths.append(dist(a,b))
            continue
        # Twice the signed change in direction from chord AM to MB
        # equals the sweep of the arc through A,M,B.
        u,v = m[0]-a[0],m[1]-a[1]
        x,y = b[0]-m[0],b[1]-m[1]
        angle = 2*atan2(u*y-v*x,u*x+v*y)
        radius = dist(a,b)/(2*sin(abs(angle)/2))
        lengths.append(radius*abs(angle))
        areas.append(radius**2*(angle-sin(angle))/2)
    return abs(fsum(areas)), fsum(lengths)


def measure(levels):
    (lo,base,holes), *pockets, (hi,_,upper) = levels
    h = hi-lo
    a,p = section(base)
    a -= fsum(section(loop)[0] for loop in holes)
    p += fsum(section(loop)[1] for loop in holes)
    volume, area = a*h, 2*a+p*h
    for z,loop,_ in pockets:
        area0, length = section(loop)
        volume -= area0*(hi-z)
        area += length*(hi-z)
    bores = [item for item in holes if isinstance(item,tuple)]
    for o,r in bores:
        R, = [item[1] for item in upper if isinstance(item,tuple) and dist(o,item[0])<1e-7]
        d = R-r
        volume -= pi*d*d*(R+2*r)/3
        area += pi*d*((sqrt(2)-1)*(R+r)-2*r)
    return volume,area


if __name__ == "__main__":
    files = sorted((ROOT/"upstream/nist").glob("*/*tc_09_*.stp"))
    assert len(files)==3
    for file in files:
        levels, _ = read(file.read_text())
        print(file.name,*measure(levels))
