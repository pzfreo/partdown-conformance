"""The two setbacks are the transverse and axial legs of a drafted wall."""
from math import atan2, degrees
import re

from families.followup import EPS, require
from families.oval_loops import prism
from solids import local
from translate import num, place
from worker import rules

AXES = dict(origin=[0,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1])


def program(a,b,h,top=None,wall=None,frame=AXES):
    lines = ['partdown 2','part "Elliptic drum" {']
    levels = [('base',0,h if wall is None else h-wall,'')]
    if wall is not None:
        require(0<wall<h and 0<top<min(a,b)**2/max(a,b))
        levels.append(('rim',h-wall,wall,',draft:'+num(degrees(atan2(top,wall)))+' deg'))
    for name,z,depth,draft in levels:
        origin = [x+z*d for x,d in zip(frame["origin"],frame["z"])]
        plane = f"xy({num(z)})" if frame==AXES else place(origin,frame["z"],frame["x"])
        lines.extend([f'  sketch {name} on {plane} {{',
                      f'    {name}Oval = ellipse({num(2*a)},{num(2*b)},center:[0,0])',
                      '  }',
                      f'  {name}Body = extrude({name},{num(depth)}{draft})'])
    return '\n'.join(lines+['}',''])


def render(req):
    direct = req.get("op")=="direct"
    p = req["a"] if direct else req
    require(p.get("kind")=="extrude")
    _,a,b,_ = prism(p)
    h = p["height"]
    require(h>0)
    if not direct:
        return program(a,b,h,frame=p["frame"])
    require(req["action"]=="chamfer_two")
    (x,y,z),(u,v,w) = [local(p,pt) for pt in req["points"]]
    d,e = req["values"]
    require(abs(z-h)<EPS and abs((x/a)**2+(y/b)**2-1)<EPS)
    level = (u/a)**2+(v/b)**2
    if abs(w-h)<EPS and level<1-EPS:
        return program(a,b,h,d,e,p["frame"])
    require(0<w<h and abs(level-1)<EPS)
    return program(a,b,h,e,d,p["frame"])


def audit(record,folder):
    from replay import lookup
    assert lookup(folder)
    files = set()
    for step in record["steps"]:
        name = step["file"]
        files.add(name)
        text = (folder/name).read_text()
        planes = re.findall(r" on (place\(.*\)) \{",text)
        for plane in planes:
            rules.frame(plane)

        def matches(t=None,w=None):
            expected = program(10.,6.,8.,t,w)
            if planes:
                assert len(planes)==(1 if w is None else 2)
                expected = expected.replace("xy(0)",planes[0])
                if w is not None:
                    expected = expected.replace("xy("+num(8.-w)+")",planes[1])
            return text==expected
        if step["op"]=="extrude":
            assert matches()
        else:
            assert step["op"]=="chamfer_two"
            assert any(matches(t,w) for t,w in
                            [(2.,1.),(1.,2.),(3**.5,1.),(1.,3**.5)])
    assert files=={p.name for p in folder.glob("*.part")}
