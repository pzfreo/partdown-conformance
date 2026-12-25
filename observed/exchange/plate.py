"""Recover multi-level sheet stock with through holes, pockets and countersinks."""
from collections import Counter
from math import atan2, cos, dist, hypot, pi, sin, tau
import re

from families.curved_sew import ids, values
from families.followup import require
from translate import num, place, vec

# Incidence of independently printed STEP coordinates in millimetres.
EPS = 1e-7


def units(data, context):
    length, = [data[k] for k in ids(data[context]) if "LENGTH_UNIT(" in data[k]]
    if "SI_UNIT(.MILLI.,.METRE.)" in length:
        return 1.0
    key, = ids(length)[:1]
    unit, = ids(data[key])
    require("SI_UNIT(.MILLI.,.METRE.)" in data[unit])
    measure = re.search(r"LENGTH_MEASURE\(([^)]+)\)", data[key])
    require(measure is not None)
    factor = float(measure[1])
    require((factor == 25.4 and "'INCH'" in length) or
            (factor == 1 and "'MILLIMETRE'" in length))
    return factor


def geometry(text, vertical):
    require(text.startswith("ISO-10303-21;") and text.rstrip().endswith("END-ISO-10303-21;"))
    records = re.findall(r"#(\d+)\s*=\s*([^;]+);", text.replace("\n", "").replace("\r", ""))
    data = dict(records)
    require(len(data) == len(records))
    solid, = [k for k,v in data.items() if v.startswith("MANIFOLD_SOLID_BREP(")]
    rep, = [v for v in data.values() if v.startswith("ADVANCED_BREP_SHAPE_REPRESENTATION(") and solid in ids(v)]
    scale = units(data, ids(rep)[-1])

    def refs(key, kind):
        require(data[key].startswith(kind+"("))
        return ids(data[key])

    def triple(key, kind):
        refs(key, kind)
        return values(data[key].rsplit("(",1)[1][:-2])

    def point(key):
        x,y,z = triple(key, "CARTESIAN_POINT")
        return (x*scale,y*scale,z*scale) if vertical else (x*scale,-z*scale,y*scale)

    def axis(curve):
        frame, = ids(data[curve])
        origin, normal, *_ = refs(frame, "AXIS2_PLACEMENT_3D")
        x,y,z = triple(normal, "DIRECTION")
        return point(origin), (z if vertical else y)/hypot(x,y,z)

    def flag(key):
        require(data[key].endswith((",.T.)",",.F.)")))
        return data[key].endswith(",.T.)")

    def vertex(key):
        p, = refs(key, "VERTEX_POINT")
        return point(p)

    def section(bound, level):
        loop, = ids(data[bound])
        edges = []
        for oe in refs(loop, "EDGE_LOOP"):
            e, = refs(oe, "ORIENTED_EDGE")
            a,b,c = refs(e, "EDGE_CURVE")
            a,b = (a,b) if flag(oe) else (b,a)
            p,q = vertex(a),vertex(b)
            require(max(abs(p[2]-level),abs(q[2]-level)) < EPS)
            arc = None
            if data[c].startswith("CIRCLE("):
                o, direction = axis(c)
                r = float(data[c].rsplit(",",1)[1][:-1])*scale
                require(abs(direction)>1-1e-12 and abs(o[2]-level)<EPS and r>0)
                require(max(abs(dist(o,u)-r) for u in (p,q))<EPS)
                sign = direction * (1 if flag(oe)==flag(e) else -1)
                def angle(t):
                    return atan2(t[1]-o[1],t[0]-o[0])
                span = (sign*(angle(q)-angle(p)))%tau if a!=b else tau
                mid = angle(p)+sign*span/2
                arc = (o[:2],r,span,(o[0]+r*cos(mid),o[1]+r*sin(mid)))
            else:
                require(data[c].startswith("LINE(") and a!=b)
            edges.append((a,b,p[:2],q[:2],arc))
        require(all(a[1]==b[0] for a,b in zip(edges,edges[1:]+edges[:1])))
        if all(e[4] for e in edges):
            o,r,_,_ = edges[0][4]
            require(all(dist(e[4][0],o)<EPS and abs(e[4][1]-r)<EPS for e in edges))
            require(abs(sum(e[4][2] for e in edges)-tau)<EPS)
            return o,r
        # The implicit closing edge must be straight.
        j = next(i for i,e in enumerate(edges) if not e[4])
        edges = edges[j+1:]+edges[:j+1]
        return [(p,arc[-1] if arc else None) for _,_,p,q,arc in edges]

    shell, = refs(solid,"MANIFOLD_SOLID_BREP")
    uses = Counter()
    faces = []
    for face in refs(shell,"CLOSED_SHELL"):
        *bounds,surf = refs(face,"ADVANCED_FACE")
        for b in bounds:
            loop, = ids(data[b])
            for oe in refs(loop,"EDGE_LOOP"):
                e, = refs(oe,"ORIENTED_EDGE")
                uses[e,flag(oe)==flag(b)] += 1
        faces.append((bounds,surf))
    require(all(uses[e,not f]==n==1 for (e,f),n in uses.items()))
    return data,faces,axis,section,scale,vertex


def read(text):
    data,faces,axis,section,scale,_ = geometry(text,False)
    levels, cones = [], []
    for bounds,surf in faces:
        origin, direction = axis(surf)
        kind = data[surf].split("(")[0]
        if kind=="PLANE":
            if abs(direction)<1e-12:
                continue
            require(abs(direction)>1-1e-12)
            outer, = [b for b in bounds if data[b].startswith("FACE_OUTER_BOUND(")]
            h = origin[2]
            levels.append((h,section(outer,h),[section(b,h) for b in bounds if b!=outer]))
        else:
            require(kind in ("CYLINDRICAL_SURFACE","CONICAL_SURFACE") and abs(direction)>1-1e-12)
            if kind=="CONICAL_SURFACE":
                _,radius,semiangle = data[surf][:-1].rsplit(",",2)
                r,angle = float(radius),float(semiangle)
                require(direction>0 and (abs(angle-pi/4)<1e-12 or angle==45))
                cones.append((origin,r*scale))
    return sorted(levels,key=lambda row:row[0]),cones


def match(a,b):
    if type(a)!=type(b):
        return False
    if isinstance(a,tuple):
        return dist(a[0],b[0])<EPS
    # Require the same complete edges, allowing a different start and
    # reversed traversal. Midpoints distinguish complementary arcs.
    if len(a) != len(b):
        return False
    def edges(loop):
        return [(p,q,m) for (p,m),(q,_) in zip(loop,loop[1:]+loop[:1])]
    candidates = edges(b)
    for p,q,m in edges(a):
        matches = [(u,v,n) for u,v,n in candidates
                   if (max(dist(u,p),dist(v,q)) < EPS or max(dist(u,q),dist(v,p)) < EPS)
                   and ((m is None and n is None) or (m and n and dist(m,n)<EPS))]
        if len(matches) != 1:
            return False
        candidates.remove(matches[0])
    return True


def shape(loop):
    if isinstance(loop,tuple):
        o,r = loop
        return f'circle(r:{num(r)},center:{vec(o)})'
    path = [vec(loop[0][0])]
    for (_,mid),(q,_) in zip(loop,loop[1:]):
        path.append(f'arc({vec(q)},through:{vec(mid)})' if mid else f'line({vec(q)})')
    return "path("+",".join(path)+")"


def render(text):
    levels, cones = read(text)
    (lo,base,holes), *floors, (hi,top,openings) = levels
    require(hi>lo and match(base,top) and holes and floors and cones)
    lines = ['partdown 2','part "Machined plate" {']
    def plane(y):
        return place([0,y,0],[0,1,0],[1,0,0])
    def operation(support,region,call):
        n = (len(lines)-2)//2
        lines.append(f'  sketch profile{n} on {support} {{ outline{n} = {region} }}')
        lines.append(f'  body{n} = '+call.format(plan=f'profile{n}'))
    operation(plane(lo),shape(base),'extrude({plan},'+num(hi-lo)+')')
    def take(loop):
        other, = [item for item in openings if match(loop,item)]
        openings.remove(other)
        return other
    for loop in holes:
        end = take(loop)
        if isinstance(loop,tuple) and abs(end[1]-loop[1])>EPS:
            o,r = loop
            radius = end[1]
            start = hi-(radius-r)
            require(lo<start<hi)
            found = [(p,s) for p,s in cones if dist(o,p[:2])<EPS]
            require(found and all(abs(s+hi-p[2]-radius)<EPS for p,s in found))
            for item in found:
                cones.remove(item)
            profile = [[0,lo],[r,lo],[r,start],[radius,hi],[0,hi]]
            support = place([o[0],0,-o[1]],[0,0,1],[1,0,0])
            operation(support,'polygon(['+','.join(map(vec,profile))+'])','cut({plan},axis:y,at:0)')
        else:
            operation(plane(hi),shape(loop),'cut({plan},depth:'+num(hi-lo)+')')
    for z,loop,inside in floors:
        require(lo<z<hi and not inside)
        take(loop)
        operation(plane(hi),shape(loop),'cut({plan},depth:'+num(hi-z)+')')
    require(not cones and not openings)
    return '\n'.join([*lines,'}',''])
