"""Recognise closed sets of exact quadratic patches in loose AP214 faces."""
import ast
from collections import Counter
from math import dist, sqrt
import re

from families.contacts import AXES
from families.followup import require
from families import quadratic
from rounds import sweep
from translate import Gap
from worker import source


def entities(text):
    require("SI_UNIT(.MILLI.,.METRE.)" in text)
    table = {}
    for key, body in re.findall(r"^#(\d+)=(.*);$", text, re.M):
        require(key not in table)
        table[key] = body
    return table


def ids(body):
    return re.findall(r"#(\d+)", body)


def values(body):
    return tuple(map(float, body.split(",")))


class Model:
    def __init__(self, text):
        self.data = entities(text)
        model, = [b for b in self.data.values() if b.startswith("SHELL_BASED_SURFACE_MODEL(")]
        self.faces = []
        edges = Counter()
        for shell in ids(model):
            face, = self.refs(shell, "OPEN_SHELL")
            bound, surface = self.refs(face, "ADVANCED_FACE")
            loop, = self.refs(bound, "FACE_OUTER_BOUND")
            chain = []
            for oe in self.refs(loop, "EDGE_LOOP"):
                e, = self.refs(oe, "ORIENTED_EDGE")
                a,b,curve = self.refs(e, "EDGE_CURVE")
                require(self.data[e].endswith(",.T.)"))
                pts = [self.vertex(a), self.vertex(b)]
                trace = self.trace(curve, pts)
                if self.data[oe].endswith(",.F.)"):
                    trace = trace[::-1]
                chain.append(trace)
                edges[trace] += 1
            require(all(prev[-1] == cur[0] for prev, cur in zip(chain[-1:]+chain, chain)))
            self.faces.append((self.data[surface], chain))
        # Match full curves including their interior controls, not just vertices.
        require(edges and all(n == 1 and edges[e[::-1]] == 1 for e,n in edges.items()))

    def refs(self, key, kind):
        body = self.data[key]
        require(body.startswith(kind+"("))
        return ids(body)

    def point(self, key, kind="CARTESIAN_POINT"):
        body = self.data[key]
        require(body.startswith(kind+"('',(") and body.endswith("))"))
        x,y,z = values(body.split("('',(")[1][:-2])
        return x,y,z

    def vertex(self, key):
        p, = self.refs(key, "VERTEX_POINT")
        return self.point(p)

    def trace(self, key, pts):
        body = self.data[key]
        if body.startswith("LINE("):
            anchor, vector = ids(body)
            direction, = self.refs(vector, "VECTOR")
            a,b = pts
            d = dist(a,b)
            require(a == self.point(anchor) and d > 0)
            require(dist(self.point(direction,"DIRECTION"), [(v-u)/d for u,v in zip(a,b)]) < 1e-12)
            return tuple(pts)
        if body.startswith("CIRCLE("):
            frame, = ids(body)
            c,z,x = self.refs(frame,"AXIS2_PLACEMENT_3D")
            center = self.point(c)
            radius = float(body.rsplit(",",1)[1][:-1])
            require(self.point(z,"DIRECTION")==AXIS and self.point(x,"DIRECTION")==RIGHT)
            require(pts[0]==pts[1]==(center[0]+radius,center[1],center[2]))
            # Include a directional marker for the two uses of a closed edge.
            return (pts[0],center,(center[0],center[1]+radius,center[2]),pts[1])
        controls = tuple(map(self.point,ids(body)))
        require(controls[0]==pts[0] and controls[-1]==pts[1])
        if body.startswith("B_SPLINE_CURVE_WITH_KNOTS('',2,"):
            require(len(controls)==3 and "(3,3),(0.,1.)" in body)
        else:
            require("B_SPLINE_CURVE(2," in body and "(3,2,3),(0.,0.5,1.)" in body)
            weights, = re.findall(r"RATIONAL_B_SPLINE_CURVE\(\(([^)]+)\)\)",body)
            require(dist(values(weights), (1,W,1,W,1))<1e-12)
        return controls

    def plane(self, body, z):
        require(body.startswith("PLANE("))
        frame, = ids(body)
        p,n,_ = self.refs(frame,"AXIS2_PLACEMENT_3D")
        require(self.point(p)[2]==z and abs(self.point(n,"DIRECTION")[2])==1)

    def turned(self, body, chain):
        require("B_SPLINE_SURFACE(2," in body and "(3,2,2,2,3)" in body)
        controls = list(map(self.point, ids(body)))
        sphere = len(controls)==45
        c = 5 if sphere else 2
        require(len(controls)==9*c)
        require(("B_SPLINE_SURFACE(2,2," in body and "(3,2,3)" in body) if sphere else
                ("B_SPLINE_SURFACE(2,1," in body and "(2,2)" in body))
        weights, = re.findall(r"RATIONAL_B_SPLINE_SURFACE\((\(.*?\))\)REPRESENTATION",body)
        weights = ast.literal_eval(weights)
        require(len(weights)==9)
        x,y,lo = controls[0]
        high = controls[c-1][2]
        radius = controls[1][0]-x if sphere else x-controls[1][0]
        x = x if sphere else controls[1][0]
        require(radius>0 and high>lo)
        if sphere:
            require(high-lo == 2*radius and len(self.faces)==1)
            require(len(chain)==2 and tuple(controls[:c]) in chain)
            levels = [(0,lo),(radius,lo),(radius,lo+radius),(radius,high),(0,high)]
        else:
            require(len(self.faces)==2 and len(chain)==3)
            base, = [(b,e) for b,e in self.faces if b.startswith("PLANE(")]
            self.plane(base[0],lo)
            require(len(base[1])==1 and base[1][0][-2]==(x,y,lo))
            require(tuple(controls[:c]) in chain and any(len(e)==4 and e[0]==controls[0] for e in chain))
            levels = [(radius,lo),(0,high)]
        for i,(u,v) in enumerate(DIRECTIONS):
            require(len(weights[i])==c)
            for j,(r,z) in enumerate(levels):
                require(controls[c*i+j]==(x+r*u,y+r*v,z))
                w = (W if i%2 else 1)*(W if sphere and j%2 else 1)
                require(abs(weights[i][j]-w)<1e-14)
        frame = dict(AXES,origin=[x,y,lo+radius if sphere else lo])
        if sphere:
            return source(dict(kind="sphere",frame=frame,radius=radius))
        return source(dict(kind="cone",frame=frame,bottom=radius,top=0,height=high-lo))

    def lens(self):
        require(len(self.faces)==4)
        caps = sorted((e[0][0][2],b,e) for b,e in self.faces if b.startswith("PLANE("))
        (lo,_,bottom),(hi,_,_) = caps
        require(hi>lo)
        for z,b,edges in caps:
            self.plane(b,z)
            require(len(edges)==2 and all(len(e)==3 and all(p[2]==z for p in e) for e in edges))
        for b,edges in self.faces:
            if b.startswith("PLANE("):
                continue
            require(b.startswith("B_SPLINE_SURFACE_WITH_KNOTS('',2,1,"))
            require("(3,3),(2,2),(0.,1.),(0.,1.)" in b and len(edges)==4)
            pts = list(map(self.point,ids(b)))
            a,m,d = pts[::2]
            require(pts[1::2]==[(x,y,hi) for x,y,z in (a,m,d)])
            require(all(z==lo for x,y,z in (a,m,d)))
            require(set(edges)=={(a,m,d),(d,pts[5]),tuple(pts[1::2][::-1]),(pts[1],a)})
        spans = [[p[:2] for p in e] for e in bottom]
        prism = dict(kind="extrude",frame=dict(AXES,origin=[0,0,lo]),height=hi-lo)
        text = sweep(prism,quadratic.path(spans),False)
        quadratic.check(text)
        return text


AXIS, RIGHT = (0,0,1), (1,0,0)
W = sqrt(0.5)
DIRECTIONS = [(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1),(1,0)]


def render(req):
    require(req["op"]=="read" and req["sew"]>0)
    try:
        model = Model(req["text"])
        for body,chain in model.faces:
            if "RATIONAL_B_SPLINE_SURFACE(" in body:
                return model.turned(body,chain)
        return model.lens()
    except (ValueError, IndexError, KeyError, SyntaxError) as exc:
        raise Gap("unsupported curved surface model") from exc
