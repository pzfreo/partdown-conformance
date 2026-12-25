"""Independently check archived loft tools against generated circular stations."""
import json
from math import dist, hypot
from pathlib import Path
import re
import sys


def numbers(line):
    return [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?",line)]


def check(path, data):
    lines = path.read_text().splitlines()
    circles = []
    radii = []
    for i,line in enumerate(lines):
        if " on xy(" in line:
            z, = numbers(line.split(" on ")[1])
            r,x,y = numbers(lines[i+1].split(" = ")[1])
            circles.append((z,x,y,r))
        if " = fillet(" in line:
            x,y,z,rho = numbers(line.split(" = ")[1])
            radii.append(rho)
            h,a,b,r = circles[len(radii)]
            assert dist((x,y,z),(a+r,b,h))<1e-12
    assert len(radii)==len(circles)-2 and len(set(radii))==1
    assert 0<radii[0]<=min(p[-1] for p in circles)/5+1e-14
    speeds = []
    for a,b in zip(circles,circles[1:]):
        assert a[0]<b[0]
        speeds.append([(y-x)/(b[0]-a[0]) for x,y in zip(a[1:],b[1:])])
    for u,v in zip(speeds,speeds[1:]):
        assert abs(v[2]-u[2])>hypot(v[0]-u[0],v[1]-u[1])+.04
    heights = data['heights']
    assert (heights[0],heights[-1])==(circles[0][0],circles[-1][0])
    error = 0
    gap = float("inf")
    for h,profile in zip(heights,data["profiles"],strict=True):
        arc = profile[0][0]["arc"]
        (a,b), = [(a,b) for a,b in zip(circles,circles[1:]) if a[0]<=h<=b[0]]
        t = (h-a[0])/(b[0]-a[0])
        actual = [(1-t)*x+t*y for x,y in zip(a[1:],b[1:])]
        error = max(error,dist(actual, [*arc["center"],arc["radius"]]))
        gap = min(gap,*(abs(h-c[0])-2*r for c,r in zip(circles[1:-1],radii,strict=True)))
    assert error<1e-12 and gap>0
    return error,gap


def main():
    inputs = {k:json.loads(v) for k,v in (line.split(" ",1) for line in sys.stdin)}
    cases = set()
    results = []
    for folder in sys.argv[1:]:
        for case in (Path(folder)/"cases").iterdir():
            assert case.name not in cases
            cases.add(case.name)
            tools = list(case.glob("tool-*.part"))
            assert tools
            results.extend(check(p,inputs[case.name]) for p in tools)
    assert cases==inputs.keys()
    print(len(cases),"cases,",len(results),"tools")
    print("maximum station error",max(a for a,b in results),"mm")
    print("minimum clearance",min(b for a,b in results),"mm")


if __name__=="__main__":
    main()
