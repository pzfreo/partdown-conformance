"""Check the public FTC08 tessellated solid without evaluating a case."""
from collections import Counter
from math import dist, fsum, hypot
from pathlib import Path
from struct import pack, unpack
import sys

root = Path(__file__).resolve().parents[2]
source = root/"upstream/nist/ap242/nist_ftc_08_asme1_ap242-e1-tg.stp"


sys.path[:0] = [str(root/"observed")]
from exchange.mesh import mesh


def properties(points, triangles):
    def cross(a,b):
        return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
    def delta(q,p):
        return tuple(x-y for x,y in zip(q,p))

    areas, volumes = [], []
    for tri in triangles:
        a,b,c = [points[i-1] for i in tri]
        n = cross(delta(b,a),delta(c,a))
        assert hypot(*n) > 0
        areas.append(hypot(*n)/2)
        volumes.append(sum(u*v for u,v in zip(n,a))/6)
    return fsum(areas), fsum(volumes)


def audit(points, raw):
    # Preserve strip parity across all repeated-index restarts.
    triangles = [tri for tri in raw if len(set(tri)) == 3]
    edges = Counter((i,j) for a,b,c in triangles for i,j in ((a,b),(b,c),(c,a)))
    assert len(set(points)) == len(points)
    assert {i for i,j in edges} == set(range(1,len(points)+1))
    assert all(v == edges[j,i] == 1 for (i,j),v in edges.items())
    # An oriented vertex link must be a single cycle, excluding pinches.
    links = [{} for _ in points]
    for a,b,c in triangles:
        for i,j,k in ((a,b,c),(b,c,a),(c,a,b)):
            links[i-1][j] = k
    for link in links:
        start = here = next(iter(link))
        while here in link:
            here = link.pop(here)
        assert here == start and not link
    graph = [set() for _ in points]
    for i,j in edges:
        graph[i-1].add(j)
    seen, queue = set(), [1]
    while queue:
        i = queue.pop()
        if i not in seen:
            seen.add(i)
            queue.extend(graph[i-1]-seen)
    assert len(seen) == len(points)
    print(len(points), "vertices", len(edges)//2, "edges", len(triangles), "triangles")
    print("Euler characteristic", len(points)-len(edges)//2+len(triangles))
    rounded = [unpack("<fff", pack("<fff", *p)) for p in points]
    assert len(set(rounded)) == len(points)
    assert all(round(x,6) == y for p,q in zip(rounded,points) for x,y in zip(p,q))
    print("maximum binary32 displacement", max(map(dist,points,rounded)))
    print("area and signed volume from published points", properties(points,triangles))
    print("area and signed volume in binary32", properties(rounded,triangles))


if __name__ == "__main__":
    faces, points, triangles = mesh(source.read_text())
    print(faces, "faces", len(triangles), "strip triples")
    audit(points, triangles)
