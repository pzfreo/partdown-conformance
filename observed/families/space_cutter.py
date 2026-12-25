"""One imported, relieved helical tooth space repeated around the spindle."""
import re

from families import elliptic_teeth as teeth, helical, imported, screws, twisted
from families.contacts import AXES, append
from families.followup import add_tool, require
from families.near_edges import NUMBER
from translate import loop, num
from worker import Program, append_cut, rules, source


def wheel(p):
    require(p["frame"]==dict(AXES,origin=[0,0,0]))
    angle = p["twist"]
    h,n = twisted.straight(dict(p,twist=abs(angle)))
    z = -h if angle<0 else 0
    edges, = p["profile"]
    if angle<0:
        edges = [helical.rotated(e,angle) for e in edges]
    edges,inside,count,o,radius,start,span,steps = teeth.space_profile(dict(p,profile=[edges]))
    require(not inside and o==[0,0])
    motion = "({plan},along:helix(pitch:"+num(h/n)+",turns:"+num(n)+",about:spindle))"
    text = 'partdown 2\npart "Tooth space" {\n'+screws.FRAME+'\n}\n'
    text = append(text,"xy("+num(z)+")",loop(steps),"sweep"+motion)
    boundary = [(pts,teeth.bounds(pts)) for pts in map(teeth.hull,edges)]
    for j,e in enumerate(span):
        if "conic" in e:
            plane,region = teeth.cap(e["conic"],False,boundary,(start+1+j)%len(edges),z)
            text = append(text,plane,region,"cut"+motion)
    if angle<0:
        for i in range(text.count("  sketch ")):
            text = text[:-2]+f"  reflection{i} = mirror(body{i}, across: xy)\n}}\n"
        text = append_cut(text,"xy(0)",rules.rect(4*radius,4*radius,0,0),h+1)
    blank = source(dict(kind="cylinder",frame=p["frame"],height=h,radius=radius))
    result = imported.attach(blank,p,text)
    return Program(result[:-2]+f"  spaces = spin(keep, count: {count}, about: z)\n}}\n", text)


def check(text,tool=None):
    if tool is None:
        return teeth.basic(text)
    spin, = re.findall(r"  spaces = spin\(keep, count: (\d+), about: z\)\n",text)
    assert int(spin)>1
    text = text.replace(f"  spaces = spin(keep, count: {spin}, about: z)\n","")
    def validate(t):
        if "along:helix" not in t:
            return teeth.basic(t)
        assert t.count(screws.FRAME)==1
        t = t.replace(screws.FRAME+"\n","")
        call = rf"(sweep|cut)\(plan(\d+),along:helix\(pitch:({NUMBER}),turns:({NUMBER}),about:spindle\)\)"
        actions = re.findall(call,t)
        assert len(actions)>1 and len({(p,n) for _,_,p,n in actions})==1
        reflect = "mirror(" in t
        for j,(op,i,pitch,n) in enumerate(actions):
            assert float(pitch)>0 and float(n)>0 and int(i)==j
            assert op==("cut" if j else "sweep")
            if reflect:
                line = f"  reflection{i} = mirror(body{i}, across: xy)\n"
                assert t.count(line)==1
                t = t.replace(line,"")
        teeth.basic(re.sub(call,r"extrude(plan\2,1)",t))
    imported.check(text,tool,validate)


def render(req):
    if req.get("kind")=="sweep_path":
        text = wheel(req)
    elif req.get("op")=="difference":
        base = wheel(req["a"])
        text = Program(add_tool(base,req["b"],True),base.tool)
    else:
        text = source(req)
    check(text,getattr(text,"tool",None))
    return text
