"""Full disk sections clipped at analytically determined heights."""
from math import pi, sqrt, tau

from edges import expand_prism
from families import alternate_frames, analytic_edges, axial, caps, creases, pivot, round_sections, separated
from families.clipped_circles import disk
from families.contacts import append
from families.followup import at, require
from rounds import sweep
from translate import place
from worker import rules, source


def check(text):
    if "finish = chamfer" in text:
        analytic_edges.check(text)
    else:
        round_sections.check(text)


def plate(p, r):
    outer, (hole,) = p["profile"]
    a = hole["arc"]
    c, b = a["center"], a["radius"]
    require(abs(a["sweep"]) == tau and r > b > 0)
    text = source(expand_prism(dict(p, profile=[outer]), r))
    for z, sign in ((0,-1), (p["height"],1)):
        window = rules.rect(b,r,-b/2,sign*r/2)
        text = pivot.piece(text,p,[*c,z],"x",None,window,True)
        text = pivot.piece(text,p,[*c,z],"x",None,(disk(r,-b),"&",window))
    return text


def turned(req):
    if req.get("op") != "fillet" or req["a"].get("op") != "fillet":
        return caps.render(req)
    first = req["a"]
    p = first["a"]
    edges, = p["profile"]
    steps = caps.cap(p,edges,[first["feature"], req["feature"]])
    base, bottom, wall, shoulder, sphere, end = steps
    a = shoulder["arc"]
    x,z = a["center"]
    r = a["radius"]
    require(0 < x < r and a["start"] == 0 and 0 < a["sweep"] < pi/2)
    u,v = at(a["center"],r,a["sweep"])
    require(u > x and v > z)
    lower = caps.compact(dict(p,profile=[[base,bottom,wall,
                   {"line":[[x+r,z],[0,z]]},{"line":[[0,z],[0,0]]}]]))
    section = disk(r,-x,z), "&", rules.rect(2*r,v-z,-r,(v+z)/2)
    text = pivot.piece(lower,p,[0,0,0],"x",None,section)
    # Above the inner tangent height the clipped disk leaves a central
    # void. The final radius u exceeds x, so the core fits at all levels.
    text = pivot.piece(text,p,[0,0,0],"x",None,rules.rect(x,v-z,-x/2,(v+z)/2))
    s = sphere["arc"]
    top = s["center"][1]+s["radius"]
    mid = at(s["center"],s["radius"],s["start"]+s["sweep"]/2)
    return pivot.piece(text,p,[0,0,0],"x",None,pivot.path([0,v],[u,v],[0,top,*mid]))


def diagonal(p):
    if p.get("kind") == "torus" and p["frame"]["origin"] != [0,0,0]:
        f = p["frame"]
        return dict(p,frame=dict(f,x=[(x+y)/sqrt(2) for x,y in zip(f["x"],f["y"])],
                                 y=[(y-x)/sqrt(2) for x,y in zip(f["x"],f["y"])]))
    if "a" in p:
        return dict(p,**{k: diagonal(p[k]) for k in ("a","b") if k in p})
    return p


def render(req):
    op = req.get("op")
    base = req
    while "a" in base:
        base = base["a"]
    if base.get("kind") == "torus":
        text = analytic_edges.render(diagonal(req))
    elif base.get("kind") == "revolve" and base["angle"] == tau:
        text = turned(req)
    elif req.get("kind") == "revolve":
        text = separated.horn(req,rotate=True,disk=disk)
    elif op in ("union", "difference", "intersection") and any(
            req[k].get("kind") == "revolve" for k in ("a", "b")):
        reverse = req["b"].get("kind") == "revolve"
        p,q = (req["b"],req["a"]) if reverse else (req["a"],req["b"])
        text = separated.horn(p,q,op,reverse,rotate=True,disk=disk)
    elif req.get("action") == "offset":
        text = plate(req["a"],req["values"][0])
    elif op == "intersection":
        a,b = req["a"],req["b"]
        p,q = (a,b) if a["kind"] == "extrude" else (b,a)
        axial.intersection(p,q)
        x = p["profile"][1][0]["arc"]["radius"]
        y,h = q["radius"],p["height"]
        text = sweep(p,rules.rect(y-x,h,-(x+y)/2,h/2),True)
    elif op == "fillet":
        text = creases.render(req,base=alternate_frames.lateral,column=round_sections.column)
    elif op == "difference" and req["a"].get("op") == "fillet":
        ball = req["b"]
        require(ball["kind"] == "sphere")
        r = ball["radius"]
        text = append(render(req["a"]),place(ball["frame"]["origin"],[0,-1,0],[1,0,0]),
                      pivot.path([0,-r],[0,r,r,0]),"cut({plan},axis:y,at:0)")
    elif op == "difference" and base.get("kind") == "box":
        text = alternate_frames.lateral(req)
    else:
        text = source(req)
    check(text)
    return text
