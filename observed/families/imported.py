"""Place a self-contained Partdown cutter by its inverse attachment frame."""
from hashlib import sha256
from math import cos, dist, hypot, sin, tau
import re

from families.contacts import AXES, append
from families.envelopes import polygon
from families.followup import add_tool, require
from families.screws import FRAME, validate_screw
from families.separated import clip
from solids import local, shifted
from translate import num, place
from worker import Program, rules, source, validate


def filename(tool):
    return "tool-"+sha256(tool.encode()).hexdigest()+".part"


def attach(stock, p, tool):
    # cut(import: ..., origin: F) maps the cutter into the stock by F^-1.
    f = p["frame"]
    inv = place(local(p,[0,0,0]),[f[k][2] for k in "xyz"],[f[k][0] for k in "xyz"])
    rules.frame(inv)
    return (stock[:-2]+'  use cutter = part("'+filename(tool)+'")\n'
            +'  keep = cut(import: cutter, origin: '+inv+')\n}\n')


def check(text, tool=None, validator=validate_screw):
    if tool is None:
        validator(text)
        return
    validator(tool)
    lines = text.splitlines(True)
    uses = [i for i,s in enumerate(lines) if s.startswith("  use ")]
    i, = uses
    assert lines[i]=='  use cutter = part("'+filename(tool)+'")\n'
    m = re.fullmatch(r"  keep = cut\(import: cutter, origin: (place\(.*\))\)\n",lines[i+1])
    assert m
    rules.frame(m[1])
    validate("".join(lines[:i]+lines[i+2:]))


def audit(record, folder, checker=check):
    files = set()
    for step in record["steps"]:
        entry = step["file"]
        files.add(entry)
        tool = None
        if "tool" in step:
            name = step["tool"]
            assert re.fullmatch(r"tool-[0-9a-f]{64}\.part",name)
            assert not (folder/name).is_symlink()
            tool = (folder/name).read_text()
            assert filename(tool)==name
            files.add(name)
        checker((folder/entry).read_text(),tool)
    assert files == {f.name for f in folder.glob("*.part")}


def box(frame, reach):
    origin = [x-reach*sum(v) for x,v in zip(frame["origin"],zip(*(frame[k] for k in "xyz")))]
    return dict(kind="box",frame=dict(frame,origin=origin),size=[2*reach]*3)


def clear_of_axis(p, q, radius, offset, section):
    """Prove disjointness by a conservative cover of the centreline."""
    step = p["angle"]/4096
    margin = section+q["radius"]+step*hypot(radius,p["rise"])/2
    for i in range(4096):
        t = (i+0.5)*step
        center = shifted(p,[radius*cos(t),radius*sin(t),offset+t*p["rise"]])
        if hypot(*local(q,center["frame"]["origin"])[:2]) <= margin:
            return False
    return True


def screw(p, q, op, reverse):
    edges, = p["profile"]
    pitch = p["rise"]*tau
    turns = p["angle"]/tau
    require(pitch>0 and turns>0)
    if len(edges)==1:
        a = edges[0]["arc"]
        x,y = a["center"]
        r = a["radius"]
        require(a["sweep"]==tau and x>r>0 and pitch>2*r)
        section = rules.circle(r,x,y)
        span = x+abs(y)+2*r
        inner = x-r
    else:
        vertices = [e["line"][0] for e in edges]
        xs,ys = zip(*vertices)
        require(len(vertices) in (3,4) and min(xs)>0 and max(ys)-min(ys)<pitch)
        require([e["line"][1] for e in edges]==vertices[1:]+vertices[:1])
        section = polygon(*vertices)
        span = max(xs)+max(map(abs,ys))
        inner = min(xs)

    def hollow(solid):
        text = source(solid)[:-2]+FRAME+"\n}\n"
        return append(text,"xz(0)",section,"cut({plan},along:helix(pitch:"+num(pitch)+
                      ",turns:"+num(turns)+",about:spindle))")

    if reverse and op=="difference":
        require(p["frame"]==dict(AXES,origin=[0,0,0]))
        return hollow(q)
    reach = span+turns*pitch+2
    if op=="intersection" and q["kind"]=="cylinder":
        ends = (q, shifted(q,[0,0,q["height"]]))
        outer = max(hypot(*local(p,e["frame"]["origin"])[:2]) for e in ends)+q["radius"]
        if outer < inner or (len(edges)==1 and clear_of_axis(p,q,x,y,r)):
            # A through-cut leaves the driver's standard terminal cut diagnostic.
            # Still construct the complete intersection in both placements.
            positive = screw(p,None,None,False)
            limit = 4*(reach+dist(q["frame"]["origin"],p["frame"]["origin"])+q["height"])
            return Program(clip(positive,q,limit),positive.tool)
    if op=="intersection":
        reach += dist(q["frame"]["origin"],p["frame"]["origin"])
        reach += sum(q.get("size",[]))+q.get("height",0)+q.get("radius",0)
        stock = q
    else:
        stock = box(p["frame"],reach)
    tool = hollow(box(dict(AXES,origin=[0,0,0]),2*reach))
    text = attach(source(stock),p,tool)
    if op in ("difference","union"):
        text = add_tool(text,q,op=="difference")
    return Program(text,tool)


def render(req):
    op = req.get("op")
    if req.get("kind")=="screw":
        text = screw(req,None,None,False)
    elif op in ("difference","intersection","union"):
        reverse = req["b"].get("kind")=="screw"
        p,q = (req["b"],req["a"]) if reverse else (req["a"],req["b"])
        require(p["kind"]=="screw")
        text = screw(p,q,op,reverse)
    else:
        text = source(req)
    check(text,getattr(text,"tool",None))
    return text
