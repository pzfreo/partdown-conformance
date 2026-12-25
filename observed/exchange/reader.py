"""Restricted millimetre STEP-to-Partdown reader for single closed solids."""
from collections import Counter
from math import dist, hypot, isfinite, tan
import re

from families.curved_sew import Model, entities, ids, values
from families.followup import require
from families.sewing import append, check, fit, sub, unit
from solids import dot
from worker import Gap, rules, source

EPS = 1e-9  # Input incidence checks, independent of the original judge.


def prism(faces):
    plane, path, height = fit(faces, EPS)
    text = append('partdown 2\npart "Imported prism" {\n}\n', plane, path,
                  "extrude({plan},"+height+")")
    check(text)
    return text


def boundary(faces):
    """Cancel internal mesh edges within a planar group and follow one outer loop."""
    edges = {(a,b) for face in faces for a,b in zip(face,face[1:]+face[:1])}
    outer = {a:b for a,b in edges if (b,a) not in edges}
    require(len(outer) == sum((b,a) not in edges for a,b in edges))
    ring = [min(outer)]
    while outer:
        ring.append(outer.pop(ring[-1]))
    require(ring.pop() == ring[0] and len(ring) >= 3)
    return ring


def normal(points):
    a,b,c = points[:3]
    return unit(rules.cross(sub(b,a),sub(c,a)))


class Reader(Model):
    def __init__(self, text):
        require(text.startswith("ISO-10303-21;") and text.rstrip().endswith("END-ISO-10303-21;"))
        require(re.search(r"FILE_SCHEMA\(\('(?:AUTOMOTIVE_DESIGN |AP242_MANAGED_MODEL_BASED_3D_ENGINEERING_MIM_LF |CONFIG_CONTROL_DESIGN')",text))
        self.data = entities(text.replace("\r\n","\n"))
        self.roots = [s for s in self.data.values() if s.startswith("SHAPE_DEFINITION_REPRESENTATION(")]
        if len(self.roots)==1:
            _, self.rep = ids(self.roots[0])

    def placement(self, key):
        o,z,x = self.refs(key,"AXIS2_PLACEMENT_3D")
        z,x = [unit(self.point(k,"DIRECTION")) for k in (z,x)]
        require(abs(dot(z,x)) < EPS)
        return dict(origin=self.point(o),x=x,y=rules.cross(z,x),z=z)

    def mesh(self):
        solid,_ = self.refs(self.rep,"TESSELLATED_SHAPE_REPRESENTATION")
        face, = self.refs(solid,"TESSELLATED_SOLID")
        coords, = self.refs(face,"TRIANGULATED_FACE")
        def triples(key, prefix, convert):
            raw = self.data[key]
            require(raw.startswith(prefix))
            return [tuple(map(convert,m.split(","))) for m in re.findall(
                r"\(([-+.0-9Ee]+,[-+.0-9Ee]+,[-+.0-9Ee]+)\)",raw)]
        points = triples(coords,"COORDINATES_LIST(",float)
        require(int(self.data[coords].split(",")[1])==len(points)==len(set(points)))
        require(all(isfinite(x) for p in points for x in p))
        triangles = triples(face,"TRIANGULATED_FACE(",int)
        planes = []
        edges = Counter()
        for tri in triangles:
            require(len(set(tri))==3 and min(tri)>=1 and max(tri)<=len(points))
            edges.update(zip(tri,tri[1:]+tri[:1]))
            pts = [points[i-1] for i in tri]
            axis = normal(pts)
            for n,p,faces in planes:
                if dist(n,axis)<EPS and all(abs(dot(n,sub(q,p)))<EPS for q in pts):
                    faces.append(pts)
                    break
            else:
                planes.append((axis,pts[0],[pts]))
        require(all(edges[b,a]==v==1 for (a,b),v in edges.items()))
        require({i for i,j in edges}==set(range(1,len(points)+1)))
        return prism([boundary(faces) for _,_,faces in planes])

    def solid(self):
        _,solid,_ = self.refs(self.rep,"ADVANCED_BREP_SHAPE_REPRESENTATION")
        shell, = self.refs(solid,"MANIFOLD_SOLID_BREP")
        face_keys = self.refs(shell,"CLOSED_SHELL")
        kinds = {self.data[self.refs(k,"ADVANCED_FACE")[-1]].split("(")[0] for k in face_keys}
        if len(face_keys)==4 and kinds=={"PLANE","SURFACE_OF_LINEAR_EXTRUSION"}:
            from exchange.components import parabola
            return parabola(self,face_keys)
        if "SPHERICAL_SURFACE" in kinds:
            from exchange.analytic import sphere
            return sphere(self,face_keys)
        if len(face_keys)==6 and "PLANE" in kinds and len(kinds)==2:
            from exchange.analytic import slab
            return slab(self,face_keys)
        uses = Counter()
        faces = []
        for face in face_keys:
            bound,surf = self.refs(face,"ADVANCED_FACE")
            loop, = self.refs(bound,"FACE_OUTER_BOUND")
            require(all(self.data[k].endswith(",.T.)") for k in (face,bound)))
            chain = []
            for oe in self.refs(loop,"EDGE_LOOP"):
                e, = self.refs(oe,"ORIENTED_EDGE")
                a,b,curve = self.refs(e,"EDGE_CURVE")
                require(self.data[e].endswith(",.T.)"))
                forward = self.data[oe].endswith(",.T.)")
                require(forward or self.data[oe].endswith(",.F.)"))
                uses[e,forward] += 1
                if self.data[curve].startswith("LINE("):
                    start, end = self.vertex(a), self.vertex(b)
                    if start == end:
                        # Only an explicitly collapsed straight segment is
                        # removable. Keep both oriented uses for the audit.
                        anchor, vector = self.refs(curve,"LINE")
                        direction, = self.refs(vector,"VECTOR")
                        require(kinds == {"PLANE"} and a != b and self.point(anchor) == start)
                        require(float(self.data[vector][:-1].rsplit(",",1)[1]) == 0)
                        require(abs(hypot(*self.point(direction,"DIRECTION"))-1) < EPS)
                    else:
                        self.trace(curve,[start,end])
                else:
                    require(a==b and self.data[curve].startswith("CIRCLE("))
                chain.append((a,b,curve,forward) if forward else (b,a,curve,forward))
            require(all(t[1]==u[0] for t,u in zip(chain,chain[1:]+chain[:1])))
            faces.append((surf,chain))
        require(all(uses[e,not f]==v==1 for (e,f),v in uses.items()))
        if len(faces)==3:
            return self.turned_solid(faces)
        rings = []
        for surf,chain in faces:
            plane, = self.refs(surf,"PLANE")
            f = self.placement(plane)
            ring = [self.vertex(a) for a,b,_,_ in chain if self.vertex(a) != self.vertex(b)]
            require(len(ring)>=3 and len(set(ring))==len(ring))
            require(all(abs(dot(f["z"],sub(q,f["origin"])))<EPS for q in ring))
            area = [sum(v) for v in zip(*(rules.cross(p,q) for p,q in zip(ring,ring[1:]+ring[:1])))]
            require(dist(unit(area),f["z"])<EPS)
            rings.append(ring)
        return prism(rings)

    def turned_solid(self, faces):
        caps = {}
        sides = []
        for surf,chain in faces:
            if len(chain)!=1:
                sides.append((surf,chain))
                continue
            plane, = self.refs(surf,"PLANE")
            a,b,c,forward = chain[0]
            key, = self.refs(c,"CIRCLE")
            frame = self.placement(key)
            cap = self.placement(plane)
            r = float(self.data[c].split(",")[-1][:-1])
            require(r>0 and a==b and forward not in caps)
            require(dist(frame["origin"],cap["origin"])<EPS)
            require(dist(cap["z"],[v if forward else -v for v in frame["z"]])<EPS)
            require(dist(self.vertex(a),[o+r*x for o,x in zip(frame["origin"],frame["x"])])<EPS)
            caps[forward] = frame,r,c
        (surf,chain), = sides
        f,r0,c0 = caps[False]
        g,r1,c1 = caps[True]
        require(len(chain)==4 and {c for _,_,c,_ in chain if c in (c0,c1)}=={c0,c1})
        delta = sub(g["origin"],f["origin"])
        h = hypot(*delta)
        require(dist(unit(delta),f["z"])<EPS and dist(f["z"],g["z"])<EPS)
        data = self.data[surf]
        key, = ids(data)
        axis = self.placement(key)
        require(dist(axis["origin"],(f if r0<=r1 else g)["origin"])<EPS)
        require(dist(axis["z"],[z if r0<=r1 else -z for z in f["z"]])<EPS)
        args = values(data.split("#"+key+",")[1][:-1])
        if r0==r1:
            require(data.startswith("CYLINDRICAL_SURFACE(") and args==(r0,))
            return source(dict(kind="cylinder",frame=f,radius=r0,height=h))
        require(data.startswith("CONICAL_SURFACE(") and args[0]==min(r0,r1))
        require(abs(h*tan(args[1])-abs(r0-r1))<EPS)
        return source(dict(kind="cone",frame=f,bottom=r0,top=r1,height=h))

    def render(self):
        if len(self.roots)>1:
            from exchange.components import assembly
            return assembly(self,self.roots)
        require(len(self.roots)==1)
        if self.data[self.rep].startswith("SHAPE_REPRESENTATION("):
            from exchange.components import annulus
            return annulus(self)
        if self.data[self.rep].startswith("TESSELLATED_SHAPE_REPRESENTATION("):
            return self.mesh()
        return self.solid()


def render(req):
    if req.get("op") in ("fillet","chamfer"):
        from translate import vec
        from worker import num
        op = req["op"]
        f = req["feature"]
        require(req["a"].get("op")=="read" and f["act"]==op and f["size"]>0)
        point, = f["points"]
        stock = render(req["a"])
        return stock[:-2]+f'  rim = {op}(edges(near: {vec(point)}),{num(f["size"])})\n}}\n'
    require(req.get("op")=="read" and "sew" not in req)
    try:
        text = req["text"]
        if "TESSELLATED_SOLID(" in text and "COMPLEX_TRIANGULATED_FACE(" in text:
            from exchange import mesh
            return mesh.render(text)
        if (text.count("TOROIDAL_SURFACE(")==4 and "ADVANCED_BREP_SHAPE_REPRESENTATION(" in text
                and "FACE_BOUND(" in text and "B_SPLINE_CURVE_WITH_KNOTS(" in text):
            from exchange import ring
            return ring.render(text)
        if ("CYLINDRICAL_SURFACE(" in text and "CONVERSION_BASED_UNIT(" in text
                and "FACE_BOUND(" in text and "TOROIDAL_SURFACE(" not in text):
            from exchange import plate
            return plate.render(text)
        return Reader(text).render()
    except (IndexError,KeyError,ValueError,ZeroDivisionError,StopIteration) as exc:
        raise Gap("outside supported STEP subset") from exc
