"""Check the public RAVEN-AMPS pairs in a supplied folder. No compiler needed."""
import csv
from hashlib import sha256
from itertools import product
from math import cos, dist, hypot, sin, tau
from pathlib import Path
import re
import sys


def refs(s):
    return re.findall(r"#(\d+)",s)


def xyz(s):
    return tuple(map(float,s.split("(")[-1].split(")")[0].split(",")))


def read(file):
    data = dict(re.findall(r"#(\d+)\s*=\s*([^;]+);",file.read_text().replace("\n","")))
    cylinders,vertices = {},set()
    for key,value in data.items():
        if value.startswith("CYLINDRICAL_SURFACE"):
            frame, = refs(value)
            origin,axis,_ = refs(data[frame])
            cylinders[int(key)] = (float(value.split(",")[-1][:-1]),xyz(data[origin]),xyz(data[axis]))
        if value.startswith("VERTEX_POINT"):
            point, = refs(value)
            vertices.add(xyz(data[point]))
    return cylinders,vertices


def main(folder):
    with Path(__file__).with_name("version3-pairs.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==6
    for row in rows:
        file = folder/row["link"].split("/")[-1]
        assert sha256(file.read_bytes()).hexdigest()==row["sha256"]
    cylinders,_ = read(folder/"knob.step")
    points = [p for r,p,a in cylinders.values() if r==1.6 and abs(a[2])==1]
    assert len(points)==30
    error = max(min(dist(p,(18.4*cos(t),18.4*sin(t),15)) for p in points)
                for t in (tau*k/30 for k in range(30)))
    assert error<1e-12
    print("Largest spin position difference in mm",error)

    cylinders,vertices = read(folder/"tray.step")
    assert {p for p in vertices if p[2]==116}==set(product(
        [-176.7,176.7],[-111,-109.5,109.5,111],[116]))
    assert {p for p in vertices if p[2]==25}==set(product(
        [-176.7,-175.2,175.2,176.7],[-97,97],[25]))
    for outer,inner,i in [(484,502,1),(492,499,1),(496,514,0),(577,553,0)]:
        r,p,a = cylinders[outer]
        s,q,b = cylinders[inner]
        assert (r,s)==(3,1.5) and p[i]==q[i] and p[2]==q[2]==3
        assert abs(a[1-i])==abs(b[1-i])==1
    holes = {p[:2] for r,p,a in cylinders.values() if r==1.75 and abs(a[2])==1}
    assert holes==set(product([90,160],[-50,70]))|set(product([-150,40],[-55,75]))
    print("Both wall heights, four bend pairs and eight grid holes verified")

    cylinders,_ = read(folder/"power_key.step")
    c = (2*2.97**2-4.2**2)/8.4
    radius = hypot(c,4.2+c)
    for k,r,x,y in [(104,radius+0.6,c,c),(112,radius-0.6,c,c),
                    (115,3.6,0,0),(132,4.8,0,0),(122,0.6,0,1),(129,0.6,0,5.5)]:
        actual,p,a = cylinders[k]
        assert abs(a[2])==1 and abs(actual-r)<1e-12 and dist(p,(x,y,2))<1e-12
    print("Stroke offsets and both slot ends verified")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main(Path(sys.argv[1]))
