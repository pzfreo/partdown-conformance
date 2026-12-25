"""Exact images of round stock under nonsingular affine maps."""
from math import atan2, cos, sin, hypot

from families.followup import require
from families.oval_loops import ELLIPSE, check as check_extrusion
from families.polyhedron import unit
from rewrite import cross
from solids import dot
from rewrite import frame
from translate import num, place
from worker import half, source


def sketch(index, origin, z, x, a, b):
    return (f"  sketch plan{index} on {place(origin,z,x)} {{\n"
            f"    r{index}_0 = ellipse({num(2*a)},{num(2*b)},center:[0,0])\n  }}\n")


LOFT = "  body0 = loft([plan0,plan1])\n}\n"
HEADER = 'partdown 2\npart "Mapped sections" {\n'


def check(text):
    if not text.endswith(LOFT):
        return check_extrusion(text)
    assert text.startswith(HEADER)
    lines = text[len(HEADER):-len(LOFT)].splitlines(keepends=True)
    assert len(lines) == 6
    for i in range(2):
        start, region, end = lines[3*i:3*i+3]
        prefix = f"  sketch plan{i} on "
        assert start.startswith(prefix) and start.endswith(" {\n")
        frame(start[len(prefix):-3])
        oval = ELLIPSE.fullmatch(region)
        assert oval and region.startswith(f"    r{i}_0 = ")
        assert min(map(float, oval.groups())) > 0 and end == "  }\n"


def axes(u, v):
    # Rotate the unit disk coordinates to diagonalise the two-column Gram matrix.
    t = atan2(2*dot(u,v), dot(u,u)-dot(v,v))/2
    a = [cos(t)*x+sin(t)*y for x,y in zip(u,v)]
    b = [-sin(t)*x+cos(t)*y for x,y in zip(u,v)]
    return unit(a), hypot(*a), hypot(*b)


def render(req):
    if req.get("op") == "transform":
        matrix = req["matrix"]
    elif req.get("op") == "direct" and req["action"] == "affine":
        matrix = [req["values"][i:i+4] for i in range(0,12,4)]
    else:
        return source(req)
    stock = req["a"]
    f = stock["frame"]
    o = [dot(row[:3],f["origin"])+row[3] for row in matrix]
    u,v,w = [[dot(row[:3],f[k]) for row in matrix] for k in "xyz"]
    top = [p+stock["height"]*d for p,d in zip(o,w)]
    normal = unit(cross(u,v))
    if dot(normal,w) < 0:
        normal = [-c for c in normal]
    require(dot(normal,w) > 0)
    text = HEADER
    if stock["kind"] == "cone":
        x,a,b = axes(u,v)
        for i,(center,r) in enumerate([(o,stock["bottom"]),(top,stock["top"])]):
            require(r > 0)
            text += sketch(i,center,normal,x,r*a,r*b)
        text += LOFT
    else:
        require(stock["kind"] == "cylinder")
        z = unit(w)
        r = stock["radius"]
        def project(q):
            return [r*(p-dot(q,z)*d) for p,d in zip(q,z)]
        x,a,b = axes(project(u),project(v))
        # Bound the axial excursion of both oblique disks by their support.
        pad = 1 + r*hypot(dot(u,z),dot(v,z))
        start = [p-pad*d for p,d in zip(o,z)]
        length = stock["height"]*hypot(*w)+2*pad
        text += sketch(0,start,z,x,a,b) + f"  body0 = extrude(plan0,{num(length)})\n}}\n"
        bound = dict(kind="cylinder",frame=dict(origin=start),radius=max(a,b),height=length)
        text = half(text,bound,o,normal)
        text = half(text,bound,top,[-c for c in normal])
    check(text)
    return text
