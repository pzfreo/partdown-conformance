"""Helical tooth arrays from exact chordal blanks and elliptic patches."""
from math import cos, sin
import re

from families import elliptic_teeth as teeth
from families import screws, twisted
from families.contacts import AXES, append
from families.followup import add_tool, require
from families.near_edges import NUMBER
from translate import loop, num
from worker import append_cut, rules, source


def rotated(e,t):
    def turn(pt):
        x,y = pt
        return [x*cos(t)-y*sin(t),x*sin(t)+y*cos(t)]
    if "line" in e:
        return dict(line=list(map(turn,e["line"])))
    if "arc" in e:
        a = e["arc"]
        return dict(arc=dict(a,center=turn(a["center"]),start=a["start"]+t))
    c = e["conic"]
    return dict(conic=dict(c,a=turn(c["a"]),b=turn(c["b"]),apex=turn(c["apex"])))


def wheel(p):
    t = p["twist"]
    h,n = twisted.straight(dict(p,twist=abs(t)))
    require(p["frame"]==dict(AXES,origin=[0,0,0]))
    edges, = p["profile"]
    z = 0
    if t<0:
        edges = [rotated(e,t) for e in edges]
        z = -h
    count,period = teeth.pattern(edges,False)
    tip = max((e["arc"] for e in edges if "arc" in e),key=lambda a:a["radius"])
    require(tip["center"]==[0,0])
    blank = [dict(line=[e["conic"]["a"],e["conic"]["b"]]) if "conic" in e else e for e in edges]
    first = next(i for i,e in enumerate(blank) if "line" in e)
    chord = loop(blank[first+1:]+blank[:first])
    text = 'partdown 2\npart "Helical wheel" {\n'+screws.FRAME+'\n}\n'
    step = "sweep({plan},along:helix(pitch:"+num(h/n)+",turns:"+num(n)+",about:spindle))"
    text = append(text,"xy("+num(z)+")",chord,step)
    if t<0:
        text = text[:-2]+"  back = mirror(body0, across: xy)\n}\n"
    boundary = [(pts,teeth.bounds(pts)) for pts in map(teeth.hull,edges)]
    for j,e in enumerate(edges[:period]):
        if "conic" not in e:
            continue
        plane,region = teeth.cap(e["conic"],False,boundary,j,z)
        i = text.count("  sketch ")
        text = append(text,plane,region,step)
        text = text[:-2]+f"  ring{i} = spin(body{i}, count: {count}, about: z)\n}}\n"
        if t<0:
            text = text[:-2]+f"  reflected{i} = mirror(ring{i}, across: xy)\n}}\n"
    if t<0:
        span = 4*tip["radius"]
        text = append_cut(text,"xy(0)",rules.rect(span,span,0,0),h+1)
    return text


def check(text,tool=None):
    assert tool is None
    if "along:helix" in text:
        assert text.count(screws.FRAME)==1
        text = text.replace(screws.FRAME+"\n","")
        call = rf"sweep\(plan(\d+),along:helix\(pitch:({NUMBER}),turns:({NUMBER}),about:spindle\)\)"
        for i,pitch,n in re.findall(call,text):
            assert float(pitch)>0 and float(n)>0 and f"  body{i} = sweep(plan{i}," in text
        text = re.sub(call,r"extrude(plan\1,1)",text)
        if "mirror(" in text:
            assert text.count("  back = mirror(body0, across: xy)\n")==1
            text = text.replace("  back = mirror(body0, across: xy)\n","")
            for i in re.findall(r"  ring(\d+) = spin",text):
                line = f"  reflected{i} = mirror(ring{i}, across: xy)\n"
                assert text.count(line)==1
                text = text.replace(line,"")
    teeth.basic(text)


def render(req):
    if req.get("kind")=="sweep_path":
        text = wheel(req)
    elif req.get("op")=="difference":
        text = add_tool(wheel(req["a"]),req["b"],True)
    else:
        text = source(req)
    check(text)
    return text
