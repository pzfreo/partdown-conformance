"""Measure the publisher's pinned loft without saving either design file.

This is a diagnostic for these two specific STEP surfaces, not a STEP reader
for scoring benchmark cases. Only Python's standard library is needed.
"""
import ast
import hashlib
import math
import re
from urllib.request import urlopen

ROOT = ("https://raw.githubusercontent.com/TurkisiEngineering/turkisi-cad-hub/"
        "a292d275be81e9630649d639d7385da89f8040e5/"
        "yayinlar/2026-12-22-opus-56-cad/dragonfly-x4/cad/")


def read(path, digest):
    with urlopen(ROOT + path, timeout=90) as response:
        data = response.read()
    assert hashlib.sha256(data).hexdigest() == digest
    return data.decode("utf-8", errors="replace")


def evaluate(row, knots, t):
    """de Boor evaluation on a cubic row with constant rational weight."""
    i = min(sum(k <= t for k in knots) - 1, len(row) - 1)
    points = row[i-3:i+1]
    for level in range(1, 4):
        for j in range(3, level - 1, -1):
            k = i - 3 + j
            a = (t - knots[k]) / (knots[k+4-level] - knots[k])
            points[j] = tuple((1-a)*x + a*y for x, y in zip(points[j-1], points[j]))
    return points[3]


source = read("kaynak/arka_kanat_iskeleti.part.txt",
              "82078d7c5302c6e84a265699e9db3ca64ad028d948c7eea0e9666b119fa22579")
step = read("dragonfly-x4-montaj.step",
            "1f014078a9ca9dd65409e6a8d98a9f0dc46b602ef2632c5d468bf73b6be34297")
sections = {}
for line in source.splitlines():
    m = re.search(r'sketch (\w+) on xz\(([-.\d]+)\).*circle\(d: ([.\d]+), center: \[([-.\d]+), ([-.\d]+)\]', line)
    if m:
        position, diameter, x, z = map(float, m.groups()[1:])
        sections[m[1]] = (-position, diameter/2, x, z)
names = re.findall(r'loft\(\[([^\]]+)\]\)', source)
assert len(names) == 1
stations = [sections[name.strip()] for name in names[0].split(',')]
assert len(stations) == 14
span = stations[-1][0]
entities = {int(k): v.strip() for k, v in re.findall(r'#(\d+)\s*=\s*(.*?);', step, re.S)}
assert 'Arka kanat damar iskeleti' in entities[222425]


def references(entity):
    return list(map(int, re.findall(r'#(\d+)', entity)))


def point(index):
    return ast.literal_eval(entities[index].split(',', 1)[1][:-1])


faces = set(references(entities[266861]))
for index in (229524, 229565):
    surface = entities[index]
    assert 'B_SPLINE_SURFACE(2,3,' in surface
    uses = [i for i in faces if index in references(entities[i])]
    assert uses
    knots = surface.split('B_SPLINE_SURFACE_WITH_KNOTS(')[1].split(',.UNSPECIFIED.')[0]
    mult_u, mult_v, u, v = ast.literal_eval(knots)
    assert mult_v == (4,) + (1,)*10 + (4,)
    assert all(a < b for a, b in zip(v, v[1:]))
    expanded = [value for value, count in zip(v, mult_v) for _ in range(count)]
    weights = ast.literal_eval(surface.split('RATIONAL_B_SPLINE_SURFACE(')[1].split(')REPRESENTATION_ITEM')[0])
    poles = [point(i) for i in references(surface)]
    rows = [poles[i:i+14] for i in range(0, len(poles), 14)]
    assert len(rows) == len(weights) == 2*(len(u)-1)+1
    for i, row in enumerate(rows):
        assert all(math.isclose(w, 0.5 if i % 2 else 1.) for w in weights[i])
        assert all(a[1] > b[1] for a, b in zip(row, row[1:]))
    errors = []
    for y, radius, cx, cz in stations:
        t = 1 - y/span
        cross = [evaluate(row, expanded, t) for row in rows]
        for a, b, c in zip(cross[::2], cross[1::2], cross[2::2]):
            # A 120-degree rational quadratic arc with weights (1,1/2,1).
            # Convert the three poles to section-centred coordinates.
            p, q, r = [(x-cx, z-cz) for x, _, z in (a,b,c)]
            errors.extend(abs(pt[1]-y) for pt in (a,b,c))
            errors.extend(abs(math.hypot(*pt)-radius) for pt in (p,r))
            errors.append(abs(math.dist(p,r)-math.sqrt(3)*radius))
            errors.append(math.dist(q, tuple(2*(x+z) for x,z in zip(p,r))))
    print(index, len(uses), 'faces,',len(stations),'stations, max residual (mm)',max(errors))
    assert max(errors) < 1e-10
