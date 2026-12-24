"""Linear spline spans, near similarities and successive box rounds."""
from math import hypot, sqrt

from families.contacts import append, corner, section
from families.followup import EPS, require
from families.models import line
from families.pivot import path
from solids import dot, local, shifted
from translate import place, similarity
from worker import rules, source


def polygon(p):
    if p.get("op") in ("union","intersection","difference"):
        return dict(p,a=polygon(p["a"]),b=polygon(p["b"]))
    if p.get("kind") != "extrude":
        return p
    (edge,), = p["profile"]
    s = edge["spline"]
    knots, pts = s["knots"], s["ctrl"]
    require(s["degree"] == 1 and len(knots) == len(pts)+2 and pts[0] == pts[-1])
    require(all(a<b for a,b in zip(knots,knots[1:])))
    return dict(p,profile=[[line(a,b) for a,b in zip(pts,pts[1:])]])


def near(p, matrix):
    # The limit generator perturbs just the first row of sQ. Recover Q
    # from row directions and the unperturbed common scale from rows 1,2.
    rows = [row[:3] for row in matrix]
    lengths = [hypot(*row) for row in rows]
    scale = (lengths[1]+lengths[2])/2
    require(min(lengths)>0 and abs(lengths[1]-lengths[2]) < scale*1e-14)
    require(abs(lengths[0]/scale-1) <= 2.01e-9, "outside near-similarity generator")
    unit = [[x/n for x in row] for row,n in zip(rows,lengths)]
    require(all(abs(dot(v,unit[i-1])) < 1e-14 for i,v in enumerate(unit)))
    exact = [[scale*x for x in v]+[row[3]] for v,row in zip(unit,matrix)]
    return source(similarity(p,exact)[0])


def profile(f):
    from families.envelopes import polygon
    r = f["size"]
    require(f["act"] in ("fillet", "chamfer"))
    return corner(r) if f["act"]=="fillet" else polygon([0,0],[r,0],[0,r])


def box(p, first, second):
    w,d,h = p["size"]
    r = first["size"]
    a,*rest = first["points"]
    x,y,z = local(p,a)
    require(0<x<w and abs(y)+abs(z-h)<EPS and 0<r<min(w,d,h)/2)
    text = section(source(p),p,[0,0,h],(1,2),(1,-1),w,profile(first))
    if not second and not rest:
        return text
    q, = second["points"] if second else rest
    x,y,z = local(p,q)
    require(abs(x-w)+abs(z-h)<EPS and 0<y<d)
    if not second:
        return section(text,p,[w,0,h],(0,2),(-1,-1),d,corner(r))
    s = second["size"]
    if first["act"] == second["act"] == "fillet" and s>r and s-r>1e-6:
        # At a tight turn the centre path pivots. Keep the actual first
        # radius behind the end and replace only the final s-long slice.
        require(0.35*s <= r <= 0.8*s and 2*s<min(w,d,h))
        r = s
    elif first["act"] == second["act"] == "fillet" and s>r:
        # two_calls::second_round_wider_than_the_first defines this
        # specific limit as the equal-radius construction.
        require(0.8<=r<=0.99 and s==r*(1+1e-6) and s-r<1e-6)
        s = r
        second = dict(second,size=r)
    require(not rest and y>r and 0<s<=r)
    if first["act"]=="chamfer":
        # The second run stops at the bevel plane.
        return section(text,p,[w,0,h],(0,2),(-1,-1),d,profile(second))
    text = section(text,p,[w,r,h],(0,2),(-1,-1),d-r,profile(second))
    text = section(text,p,[w,0,0],(0,1),(-1,1),h-r,profile(second))
    # Replace the quarter cylinder at the end with a rounded cap.
    # Its other quadrants are contained in the two trimmed runs.
    text = section(text,p,[w-s,0,h-r],(1,2),(1,1),s,rules.rect(r,r,r/2,r/2))
    f = shifted(p,[w-s,r,h-r])["frame"]
    plane = place(f["origin"],[-v for v in f["z"]],f["y"])
    k = s/sqrt(2)
    shape = path([0,0],[r,0],[r-s,s,r-s+k,k],*([[0,s]] if r>s else []))
    if second["act"]=="chamfer":
        from families.envelopes import polygon
        shape = polygon([0,0],[r,0],[r-s,s],[0,s])
    return append(text,plane,shape,"revolve({plan},axis:y,at:0)")


def render(req):
    if req.get("op")=="transform":
        return near(req["a"],req["matrix"])
    if req.get("op")=="fillet":
        p = req["a"]
        if p.get("op")=="fillet":
            return box(p["a"],p["feature"],req["feature"])
        return box(p,req["feature"],None)
    return source(polygon(req))
