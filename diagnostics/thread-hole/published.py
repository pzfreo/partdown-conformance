"""Check the publisher's five AP242 hole sets offline, without compiling CAD."""
from math import dist, sqrt
from pathlib import Path
import re
import sys


def inspect(path, thread, d, points, depth):
    text=path.read_text()
    assert "SI_UNIT(.MILLI.,.METRE.)" in text
    entities=dict(re.findall(r"#(\d+)=(.*?);",text))
    def vector(key):
        coords,=re.findall(r"\(([^()]+)\)",entities[key])
        return tuple(map(float,coords.split(",")))

    def locations(kind):
        pattern=kind+r"\('',#(\d+),"+re.escape(str(d/2))+r"\);"
        for placement in re.findall(pattern,text):
            o,z,x=re.findall(r"#(\d+)",entities[placement])
            yield vector(o),vector(z)

    assert text.count("'"+thread+" THREAD'")==len(points)
    assert text.count("LENGTH_MEASURE("+str(d)+"),")==len(points)
    rings=[v for v,_ in locations("CIRCLE")]
    actual=list(locations("CYLINDRICAL_SURFACE"))
    assert len(actual)==len(points)
    for point,axis in points:
        match,=[a for a in actual if dist(a[0],point)<1e-10]
        assert match[1]==axis
        end=[u+depth*v for u,v in zip(point,axis)]
        for p in (point,end):
            assert any(dist(c,p)<1e-10 for c in rings), (path,p)
    print(path.name,len(points),thread,d)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    root=Path(sys.argv[1])
    inspect(root/"05.step","M4",3.3,[((x,56,10),(0,0,-1)) for x in (-120,-70)],10)
    inspect(root/"21.step","M5",4.2,[((-67,y,z),(-1,0,0)) for y in (-13,64) for z in (-78,-10,13)]
            +[((-77,-2,z),(1,0,0)) for z in (-32,2)],10)
    t=28/sqrt(2)
    inspect(root/"32.step","M4",3.3,[((x,y,0),(0,0,1)) for x in (-t,t) for y in (-t,t)],14)
    inspect(root/"37.step","M4",3.3,[((5,0,z),(-1,0,0)) for z in range(-450,451,60)],5)
    inspect(root/"51.step","M4",3.3,[((x,-2.5,0),(0,1,0)) for x in (7,21)],5)
