"""Extend the unrounded ends, dilate a convex inset, trim to original ends."""

from families.followup import EPS, require
from families.polyhedron import bounds, topology, rounded_intersection
from families.separated import horn
from solids import dot, resize
from worker import half, source


def rolled(req):
    fs = []
    while req.get("op")=="fillet":
        fs.insert(0,req["feature"])
        req = req["a"]
    boxes = []
    while req.get("op")=="intersection":
        boxes.insert(0,req["b"])
        req = req["a"]
    boxes.insert(0,req)
    require(len(boxes)==6 and all(b.get("kind")=="box" for b in boxes))
    planes = bounds(boxes)
    # Each stock half-space has its inner face at local x=0.
    vertices,edges,faces = topology(planes)
    require(set(faces)==set(range(0,36,6)) and len(edges)==12)
    r = fs[0]["size"]
    require(0<r and len(fs[0]["points"])==4 and len(fs)<=3)

    def incident(p):
        require(all(dot(n,p)<=d+EPS for n,d in planes))
        touched = {i for i,(n,d) in enumerate(planes) if abs(dot(n,p)-d)<EPS}
        require(len(touched)==2)
        return frozenset(touched)

    walls = set(faces)-{0,6}
    upright = {frozenset(set(a)&set(b)) for a,b in edges if (set(a)&set(b))<=walls}
    require(len(upright)==4 and upright=={incident(p) for p in fs[0]["points"]})
    trim = {0,6}
    for feature in fs[1:]:
        point, = feature["points"]
        hit = incident(point)
        require(feature["size"]==r and len(hit & walls)==1 and len(hit & trim)==1)
        trim -= hit
    for i in trim:
        boxes[i//6] = resize(boxes[i//6], {(0,0):3*r})
    longer = boxes[0]
    for b in boxes[1:]:
        longer = dict(op="intersection",a=longer,b=b)
    points,extended,active = topology(bounds(boxes))
    require(active.keys()==faces.keys() and len(extended)==12)
    mid = [[(x+y)/2 for x,y in zip(points[a],points[b])] for a,b in extended]
    text = source(rounded_intersection(longer,dict(size=r,points=mid)))
    for i in sorted(trim):
        n,d = planes[i]
        text = half(text,boxes[0],[d*x for x in n],[-x for x in n])
    return text


def render(req):
    op = req.get("op")
    if op=="fillet":
        return rolled(req)
    if req.get("kind")=="revolve":
        return horn(req,rotate=True)
    if op in ("union","difference","intersection"):
        for a,b in (("a","b"),("b","a")):
            if req[a].get("kind")=="revolve":
                return horn(req[a],req[b],op,a=="b",rotate=True)
    return source(req)
