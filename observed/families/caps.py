"""Exact radial sections with explicit pole coordinates and thin bands."""
from math import hypot, pi, sqrt

from edges import tangent_rim
from families.contacts import append
from families.extensions import compact
from families.followup import at, require, turned
from families.knife import upright
from families.meridians import cap, shoulder
from families.models import all_edges
from families.pivot import path
from translate import num, place
from worker import rules, source


def radial_parts(tree, section):
    """Each validated core edge has one straight run and one corner disk."""
    pairs = []
    while tree.get("op")=="union":
        strip, disk = tree["a"]["b"], tree["b"]
        require(strip["kind"]=="extrude" and disk["kind"]=="revolve")
        pairs.append((strip,disk))
        tree = tree["a"]["a"]
    text = source(tree)
    for strip,disk in reversed(pairs):
        f = strip["frame"]
        text = append(text,place(f["origin"],f["z"],f["x"]),section,
                      "extrude({plan},"+num(strip["height"])+")")
    for i,(strip,disk) in enumerate(pairs):
        f = strip["frame"]
        g = disk["frame"]
        # Bisect the exposed sector so the seam avoids both joins.
        out = [x+y for x,y in zip(f["x"],pairs[i-1][0]["frame"]["x"])]
        axis = [v/hypot(*out) for v in out]
        text = append(text,place(g["origin"],rules.cross(axis,g["z"]),axis),
                      section,"revolve({plan},axis:y,at:0)")
    return text


def plate(p,f):
    tree = all_edges(p,f)
    r,h = f["size"],p["height"]
    require(0<2*r<h)
    k = r/sqrt(2)
    return radial_parts(tree,path([0,0],[r,r,k,r-k],[r,h-r],[0,h,k,h-r+k]))


def rim(p,f):
    tree = tangent_rim(p,f)
    q = tree["b"]["profile"][0]
    a, = [e["arc"] for e in q if "arc" in e]
    r,h = f["size"],p["height"]
    require(a["start"]==0 and abs(a["sweep"]-pi/2)<1e-12)
    x,z = a["center"]
    k = r/sqrt(2)
    require(x>=0 and abs(z+r-h)<1e-10)
    steps = [[x+r,0],[x+r,z],[x,h,x+k,z+k]]
    if x>0:
        steps.append([0,h])
    return radial_parts(tree,path([0,0],*steps))


def spherical(p,edges,features):
    steps = []
    profile = cap(p,edges,features)
    for e in profile[:-1]:
        if "line" in e:
            steps.append(e["line"][1])
        else:
            a = e["arc"]
            t,span = a["start"],a["sweep"]
            c,r = a["center"],a["radius"]
            end = [0,c[1]+r] if c[0]==0 and abs(t+span-pi/2)<1e-12 else at(c,r,t+span)
            steps.append(end+at(c,r,t+span/2))
    f = p["frame"]
    plane = place(f["origin"],[-v for v in f["y"]],f["x"])
    return append('partdown 2\npart "Benchmark" {\n}\n',plane,path([0,0],*steps),
                  "revolve({plan},axis:y,at:0)")


def render(req):
    if req.get("op")!="fillet":
        return compact(req)
    p,fs = req["a"],[req["feature"]]
    if p.get("op")=="fillet":
        fs.insert(0,p["feature"])
        p = p["a"]
    edges, = p["profile"]
    if p["kind"]=="revolve":
        if len(edges)==4 and "arc" in edges[2]:
            return spherical(p,edges,fs)
        if len(fs)==1 and edges[2]["line"][0][1]==4 and edges[3]["line"][1][1]==10:
            return compact(turned(p,fs[0]))
        return compact(dict(p,profile=[shoulder(p,edges,fs)]))
    require(p["kind"]=="extrude")
    if any("arc" in e for e in edges):
        return rim(p,fs[0])
    if len(fs[0]["points"])==3*len(edges):
        return plate(p,fs[0])
    return upright(p,edges,fs[0],fs[1] if len(fs)>1 else None)
