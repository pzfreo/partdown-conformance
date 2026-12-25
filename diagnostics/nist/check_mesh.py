"""Compare oriented facet sets of an FTC08 export and the public strip source."""
from collections import Counter
from pathlib import Path
import re
from struct import pack, unpack
import sys

from strips import mesh, source


def cycle(triangle):
    a,b,c = triangle
    return min((a,b,c),(b,c,a),(c,a,b))


def check(path):
    _,points,strips = mesh(source.read_text())
    expected = Counter(cycle(t) for t in strips if len(set(t))==3)
    binary = {unpack("<fff",pack("<fff",*p)):i for i,p in enumerate(points,1)}
    assert len(binary)==len(points)
    data = dict(re.findall(r"#(\d+)\s*=\s*([^;]+);",path.read_text().replace("\n","")))

    def refs(key,kind):
        assert data[key].startswith(kind+"(")
        return re.findall(r"#(\d+)",data[key])

    def positive(key):
        assert data[key].endswith((".T.)",".F.)"))
        return data[key].endswith(".T.)")

    def vertex(key):
        p, = refs(key,"VERTEX_POINT")
        refs(p,"CARTESIAN_POINT")
        coords = tuple(map(float,data[p].split("(")[-1][:-2].split(",")))
        return binary[coords]

    solid, = [k for k,v in data.items() if v.startswith("MANIFOLD_SOLID_BREP(")]
    shell, = refs(solid,"MANIFOLD_SOLID_BREP")
    actual = Counter()
    for face in refs(shell,"CLOSED_SHELL"):
        bound,plane = refs(face,"ADVANCED_FACE")
        refs(plane,"PLANE")
        loop, = refs(bound,"FACE_OUTER_BOUND")
        edges = []
        for oe in refs(loop,"EDGE_LOOP"):
            edge, = refs(oe,"ORIENTED_EDGE")
            a,b,line = refs(edge,"EDGE_CURVE")
            if data[line].startswith("SURFACE_CURVE("):
                line = refs(line,"SURFACE_CURVE")[0]
            refs(line,"LINE")
            edges.append((a,b) if positive(oe) else (b,a))
        assert all(b==c for (_,b),(c,_) in zip(edges,edges[1:]+edges[:1]))
        tri = [vertex(a) for a,b in edges]
        if not positive(bound):
            tri.reverse()
        actual[cycle(tri)] += 1
    assert actual==expected
    print(len(binary),"binary32 coordinates and",sum(actual.values()),"oriented triangles matched")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    check(Path(sys.argv[1]))
