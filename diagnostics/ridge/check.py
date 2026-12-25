"""Check the two tilted sections after undoing the imported cutter placement."""
from math import dist
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"diagnostics"))
from projected.check import parse, cross, dot


def verify(stock,path,scale=1):
    frame,=re.findall(r'cut\(import: cutter, origin: place\((.*)\)\)',stock)
    coords=parse(frame)
    o,z,x=coords[:3],coords[3:6],coords[6:]
    y=cross(z,x)
    sections=re.findall(r"on xy\((.*?)\) \{ .*? = path\((.*)\) \}",path)
    assert len(sections)==2
    if "Roof chain" in path:
        assert path.count("cut(loft: [base,cap])")==1
        foot,end=re.findall(r"on place\((.*?)\) \{",path)
        assert parse(foot)==coords
        assert dist(parse(end),[a+10*b for a,b in zip(o,z)]+z+x)<1e-10
    else:
        assert path.count("loft([base,cap])")==1
    errors=[]
    for (height,line),intercept in zip(sections,[40,-40]):
        assert line.count("spline(")==2
        nums=parse(line)
        assert len(nums)==18
        pts=[[*nums[i:i+2],float(height)] for i in range(0,len(nums),2)]
        ds=[dist(a,b) for a,b in zip(pts,pts[1:7])]
        assert len(ds)==6 and max(ds)-min(ds)<1e-10
        for n,(point,u) in enumerate(zip(pts,[-5,0,5,10,15,20,25,25,-5])):
            h=16 if n>=7 else 3+2*(u/10)**3 if u<=10 else 7-2*((20-u)/10)**3
            expected=[scale*u,scale*(intercept+h-.4*u),scale*h]
            measured=[dot([a-b for a,b in zip(point,o)],axis) for axis in (x,y,z)]
            errors.append(dist(expected,measured))
    assert max(errors)<1e-10
    return max(errors)


if __name__=="__main__":
    for p in Path(sys.argv[1]).rglob("01-slab.part"):
        tools=[(q,q.read_text()) for q in p.parent.glob("tool-*.part")]
        errors=[verify(p.read_text(),text) for _,text in tools if 'part "Roof tool"' in text]
        assert len(errors)==1
        for q,text in tools:
            if 'part "Roof chain"' in text:
                stock,=[part for _,part in tools if q.name in part]
                errors.append(verify(stock,text))
        print(p.parent.name,max(errors))
