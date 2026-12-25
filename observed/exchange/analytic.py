"""Restricted AP214 reader for spherical patches and planar spline roofs."""
from collections import Counter
from math import dist, hypot
import re

from families.curved_sew import ids
from families.followup import require
from families.sewing import sub, unit
from solids import dot
from worker import num, place
from worker import half, rules, source

EPS = 1e-9


def flag(reader, key):
    body = reader.data[key]
    require(body.endswith((",.T.)",",.F.)")))
    return body.endswith(",.T.)")


def sphere(reader, faces):
    """A complete sphere with two vertex loops, or a hemisphere and equator."""
    surfaces = {}
    for face in faces:
        *bounds,surf = reader.refs(face,"ADVANCED_FACE")
        kind = reader.data[surf].split("(")[0]
        require(flag(reader,face) and kind not in surfaces)
        surfaces[kind] = bounds,surf
    bounds,surf = surfaces.pop("SPHERICAL_SURFACE")
    axis, = reader.refs(surf,"SPHERICAL_SURFACE")
    frame = reader.placement(axis)
    radius = float(reader.data[surf].rsplit(",",1)[1][:-1])
    require(radius>0)
    center = frame["origin"]
    if not surfaces:
        points = set()
        for bound in bounds:
            loop, = reader.refs(bound,"FACE_BOUND")
            vertex, = reader.refs(loop,"VERTEX_LOOP")
            require(flag(reader,bound))
            points.add(reader.vertex(vertex))
        require(len(bounds)==len(points)==2)
        for sign in (-1,1):
            pole = [o+sign*radius*z for o,z in zip(center,frame["z"])]
            require(min(dist(p,pole) for p in points)<EPS)
        return source(dict(kind="sphere",frame=frame,radius=radius))

    (flat,),plane = surfaces.pop("PLANE")
    curved, = bounds
    require(not surfaces)
    def equator(bound):
        loop, = reader.refs(bound,"FACE_OUTER_BOUND")
        oe, = reader.refs(loop,"EDGE_LOOP")
        edge, = reader.refs(oe,"ORIENTED_EDGE")
        return edge,flag(reader,oe)==flag(reader,bound)
    e,positive = equator(flat)
    require(equator(curved)==(e,not positive))
    a,b,c = reader.refs(e,"EDGE_CURVE")
    require(a==b and flag(reader,e))
    circle, = reader.refs(c,"CIRCLE")
    rim = reader.placement(circle)
    support, = reader.refs(plane,"PLANE")
    cap = reader.placement(support)
    require(cap["origin"]==rim["origin"]==center)
    require(float(reader.data[c].rsplit(",",1)[1][:-1])==radius)
    require(dist(reader.vertex(a),[o+radius*x for o,x in zip(center,rim["x"])])<EPS)
    require(dist(cap["z"],[x if positive else -x for x in rim["z"]])<EPS)
    # Local sketch Y points into the material, opposite the cap normal.
    y = [-v for v in cap["z"]]
    p = place(center,rules.cross(rim["x"],y),rim["x"])
    r = num(radius)
    return ('partdown 2\npart "Hemisphere" {\n'
            f'  sketch profile on {p} {{\n'
            f'    quarter = path([0,0],line([{r},0]),arc([0,{r}],center:[0,0],way:ccw))\n'
            '  }\n  solid = revolve(profile,axis:y,at:0)\n}\n')


def roof(reader,key):
    """A tensor product grid spanning a rectangle, possibly stationary at one end."""
    body = reader.data[key]
    match = re.fullmatch(r"(\w+)\('',(\d+),(\d+),\(([(#),0-9]+)\),\.UNSPECIFIED\.,"
                         r"\.F\.,\.F\.,\.F\.(.*)\)",body)
    require(match is not None)
    kind,u,v,grid,knots = match.groups()
    rows = re.findall(r"\((#[0-9,#]+)\)",grid)
    require(grid==",".join("("+row+")" for row in rows))
    net = [[reader.point(k) for k in ids(row)] for row in rows]
    m,n = len(net),len(net[0])
    require(all(len(row)==n for row in net))
    form = (int(u),int(v),m,n)
    if kind=="B_SPLINE_SURFACE_WITH_KNOTS":
        require((form,knots) in (
            ((1,1,2,2),",(2,2),(2,2),(0.,1.),(0.,1.),.UNSPECIFIED."),
            ((2,1,4,2),",(3,1,3),(2,2),(0.,0.5,1.),(0.,1.),.UNSPECIFIED.")))
    else:
        require(not knots and (kind,form) in (
            ("BEZIER_SURFACE",(2,2,3,3)),("QUASI_UNIFORM_SURFACE",(2,2,4,4)),
            ("UNIFORM_SURFACE",(1,1,2,2))))
    xs = [row[0][0] for row in net]
    ys = [p[1] for p in net[0]]
    require(xs==sorted(xs) and ys==sorted(ys) and xs[0]<xs[-1] and ys[0]<ys[-1])
    o = net[0][0]
    normal = unit(rules.cross(sub(net[-1][0],o),sub(net[0][-1],o)))
    for x,row in zip(xs,net):
        for y,p in zip(ys,row):
            require(p[:2]==(x,y) and abs(dot(normal,sub(p,o)))<EPS)
    return normal,[net[0][0],net[-1][0],net[-1][-1],net[0][-1]]


def slab(reader,faces):
    """Recover the solid from exact vertices and six incident supports."""
    _,_,context = reader.refs(reader.rep,"ADVANCED_BREP_SHAPE_REPRESENTATION")
    uncertainty, = re.findall(r"GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT\(\(#(\d+)\)\)",
                              reader.data[context])
    raw = reader.data[uncertainty]
    require(raw.startswith("UNCERTAINTY_MEASURE_WITH_UNIT("))
    measure, = re.findall(r"LENGTH_MEASURE\(([^)]+)\)",raw)
    tol = float(measure)
    require(0<tol<=1e-5)
    top = []
    walls = []
    uses = Counter()
    for face in faces:
        bound,surf = reader.refs(face,"ADVANCED_FACE")
        loop, = reader.refs(bound,"FACE_OUTER_BOUND")
        require(flag(reader,face) and flag(reader,bound))
        chain = []
        for oe in reader.refs(loop,"EDGE_LOOP"):
            edge, = reader.refs(oe,"ORIENTED_EDGE")
            a,b,curve = reader.refs(edge,"EDGE_CURVE")
            anchor,vec = reader.refs(curve,"LINE")
            direction, = reader.refs(vec,"VECTOR")
            d = unit(reader.point(direction,"DIRECTION"))
            require(float(reader.data[vec].rsplit(",",1)[1][:-1])>0)
            p,q = reader.vertex(a),reader.vertex(b)
            # The file's uncertainty bounds the distance from each vertex
            # to the redundant infinite line. Do not move the vertices.
            for point in (p,q):
                require(hypot(*rules.cross(d,sub(point,reader.point(anchor))))<=tol)
            require(dot(d,sub(q,p))>0 and flag(reader,edge))
            forward = flag(reader,oe)
            uses[edge,forward] += 1
            chain.append((a,b) if forward else (b,a))
        require(len(chain)==4 and all(e[1]==n[0] for e,n in zip(chain,chain[1:]+chain[:1])))
        ring = [reader.vertex(a) for a,b in chain]
        require(len(set(ring))==4)
        if reader.data[surf].startswith("PLANE("):
            placement, = reader.refs(surf,"PLANE")
            f = reader.placement(placement)
            require(all(abs(dot(f["z"],sub(q,f["origin"])))<EPS for q in ring))
            for p,q,r in zip(ring,ring[1:]+ring[:1],ring[2:]+ring[:2]):
                require(dot(rules.cross(sub(q,p),sub(r,q)),f["z"])>0)
            walls.append(ring)
        else:
            normal,corners = roof(reader,surf)
            require(any(ring==corners[i:]+corners[:i] for i in range(4)))
            top.append((normal,corners))
    require(len(uses)==24 and all(uses[e,not f]==v==1 for (e,f),v in uses.items()))
    (normal,corners), = top
    bottom = min(p[2] for wall in walls for p in wall)
    require(bottom<min(p[2] for p in corners))
    foot = [(x,y,bottom) for x,y,z in corners]
    expected = [set(foot)]+[{foot[i-1],foot[i],corners[i-1],corners[i]} for i in range(4)]
    require(len(walls)==5 and all(r in list(map(set,walls)) for r in expected))
    x,y,_ = corners[0]
    width,depth,_ = sub(corners[2],corners[0])
    stock = dict(kind="box",frame=dict(origin=[x,y,bottom],x=[1,0,0],y=[0,1,0],z=[0,0,1]),
                 size=[width,depth,max(z for x,y,z in corners)-bottom+1])
    return half(source(stock),stock,corners[0],[-v for v in normal])
