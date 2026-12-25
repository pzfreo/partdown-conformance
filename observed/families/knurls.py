"""Mirror a positive sweep for the opposing band on a heat-set insert."""
from math import cos, sin, tau
import re

from families import screws
from families.contacts import AXES, append
from families.followup import require
from families.near_edges import NUMBER
from translate import loop, num
from worker import append_cut, rules, validate


def band(p,stock=None):
    from families.twisted import straight
    t = p["twist"]
    h,n = straight(dict(p,twist=abs(t)))
    f = p["frame"]
    z = f["origin"][2]
    require(z>0 and f==dict(AXES,origin=[0,0,z]))
    outer,(hole,) = p["profile"]
    require("line" in outer[-1] and all("line" in e or "arc" in e for e in outer))
    a = hole["arc"]
    require(a["center"]==[0,0] and a["sweep"]==-tau)
    if t<0:
        # The source starts at the reflected top of the band.
        def rotate(pt):
            x,y = pt
            return [x*cos(t)-y*sin(t),x*sin(t)+y*cos(t)]
        def edge(e):
            if "line" in e:
                return dict(line=list(map(rotate,e["line"])))
            c = e["arc"]
            return dict(arc=dict(c,center=rotate(c["center"]),start=c["start"]+t))
        outer = [edge(e) for e in outer]
        z = -z-h
    region = (loop(outer[:-1]),"-",rules.circle(a["radius"],0,0))
    text = stock or 'partdown 2\npart "Knurled band" {\n}\n'
    if screws.FRAME not in text:
        text = text[:-2]+screws.FRAME+"\n}\n"
    i = text.count("  sketch ")
    text = append(text,"xy("+num(z)+")",region,
                  "sweep({plan},along:helix(pitch:"+num(h/n)+",turns:"+num(n)+",about:spindle))")
    if t<0:
        text = text[:-2]+f"  reflected = mirror(body{i}, across: xy)\n}}\n"
        span = 4*max(abs(x) for e in outer if "line" in e for pt in e["line"] for x in pt)
        text = append_cut(text,"xy(0)",rules.rect(span,span,0,0),-z+1)
    return text


def check(text):
    if "  reflected = " in text:
        expr = r"  reflected = mirror\(body(\d+), across: xy\)\n"
        i, = re.findall(expr,text)
        assert f"body{i} = sweep(plan{i}," in text
        text = re.sub(expr,"",text)
    assert text.count(screws.FRAME)==1
    call = rf"sweep\(plan(\d+),along:helix\(pitch:({NUMBER}),turns:({NUMBER}),about:spindle\)\)"
    for i,pitch,n in re.findall(call,text):
        assert float(pitch)>0 and float(n)>0 and f"  sketch plan{i} on xy(" in text
    text = re.sub(call,r"extrude(plan\1,1)",text)
    if "along:helix" in text:
        screws.validate_screw(text)
    else:
        validate(text.replace(screws.FRAME+"\n",""))


def build(req):
    if req.get("kind")=="sweep_path":
        return band(req)
    if req.get("op")=="difference":
        return screws.add_stock(build(req["a"]),req["b"],True)
    require(req.get("op")=="union")
    left,right = req["a"],req["b"]
    if right.get("op")=="intersection":
        base = left["a"]["a"]
        text = screws.add_stock(screws.fastener(right),base)
        return band(left["b"],band(left["a"]["b"],text))
    if left.get("kind")=="revolve":
        return screws.add_stock(band(right),left)
    return band(right,build(left))
