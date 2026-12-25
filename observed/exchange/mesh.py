"""Losslessly index FTC08 strips before conversion to the binary STL transport."""
from base64 import b64encode
from hashlib import sha256
from math import hypot
import re
from struct import pack, unpack


def numbers(row):
    return [int(v) for v in re.findall(r"\d+", row)]


def mesh(text):
    entities = dict(re.findall(r"#(\d+)\s*=\s*([^;]+);", text.replace("\n","")))
    solid, = [v for v in entities.values() if v.startswith("TESSELLATED_SOLID(")]
    faces = re.findall(r"#(\d+)", solid)
    triangles = []
    table = None
    for key in faces:
        match = re.fullmatch(r"COMPLEX_TRIANGULATED_FACE\('',#(\d+),(\d+),\(.*?\),#\d+,"
                             r"\(([\d,]+)\),\((.*?)\),\(\)\)", entities[key])
        assert match, key
        ref, count, indices, strips = match.groups()
        if table is None:
            table = ref
        assert ref == table
        vertices = numbers(indices)
        assert len(vertices) == int(count)
        for row in re.findall(r"\(([\d,]+)\)", strips):
            ids = numbers(row)
            assert min(ids) >= 1 and max(ids) <= len(vertices) and len(ids) >= 3
            for j in range(len(ids)-2):
                a, b, c = [vertices[k-1] for k in ids[j:j+3]]
                triangles.append((b,a,c) if j%2 else (a,b,c))
    coords = entities[table]
    assert coords.startswith("COORDINATES_LIST(")
    points = [tuple(map(float, row.split(","))) for row in re.findall(r"\(([-.\dE+,]+)\)", coords)]
    assert int(coords.split(",")[1]) == len(points)
    return len(faces), points, triangles


def render(text):
    from worker import MeshProgram, Gap
    # Pin the audited representation, units and strip restart convention.
    normalized = text.replace("\r\n","\n")
    if sha256(normalized.encode()).hexdigest()!="841a9ac51a32fe25b872f283b0b8770c77fee4e34adc8499f88a6e1bafd8e578":
        raise Gap("unverified tessellation")
    _,points,raw = mesh(normalized)
    triples = [t for t in raw if len(set(t))==3]
    rounded = [unpack("<fff",pack("<fff",*p)) for p in points]
    if len(set(rounded))!=len(points) or any(
            round(x,6)!=y for p,q in zip(rounded,points) for x,y in zip(p,q)):
        raise Gap("STL conversion loses printed coordinates")
    data = bytearray(80)+pack("<I",len(triples))
    for triple in triples:
        a,b,c = [rounded[i-1] for i in triple]
        u = [x-y for x,y in zip(b,a)]
        v = [x-y for x,y in zip(c,a)]
        n = [u[i-2]*v[i-1]-u[i-1]*v[i-2] for i in range(3)]
        data += pack("<12fH",*(x/hypot(*n) for x in n),*a,*b,*c,0)
    return MeshProgram(b64encode(data))
