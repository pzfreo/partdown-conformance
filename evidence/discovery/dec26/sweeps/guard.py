"""Check the four plotted frame sweeps in the public Dragon top guard."""
import hashlib
from math import cos, radians, sin
from pathlib import Path
import re
import sys


def refs(entity):
    return [int(i) for i in re.findall(r'#(\d+)', entity)]


def vector(entity):
    return tuple(float(v) for v in entity.split('(')[-1].split(')')[0].split(','))


def inspect(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != 'dae0b49520ce55eaec47581142de646d030a7859444813c345fd6cfc76a822d8':
        raise ValueError('Expected the published top_guard.step at dedf7722')
    d = {int(i): s for i, s in re.findall(r'^#(\d+)=(.*);$', data.decode(), re.M)}
    shell, = [s for s in d.values() if s.startswith('CLOSED_SHELL(')]

    def vertices(i):
        s = d[i]
        if s.startswith('VERTEX_POINT('):
            yield vector(d[refs(s)[0]])
        elif s.startswith(('FACE_', 'EDGE_LOOP(', 'ORIENTED_EDGE(', 'EDGE_CURVE(')):
            for k in refs(s):
                yield from vertices(k)

    # The plotted corner radius is the apothem divided by cos(pi/n).
    # Each straight side projects to a constant on its midpoint radial axis.
    c = 40.9 - 9.6 - 1
    b = (c - 5.3) / cos(radians(15)) - 5.3
    for sides, flat, width, z0, pair in (
        (6, b - 10.6, 1, 6.4, (8360, 9717)),
        (6, b, 1.1, 7, (9159, 8953)),
        (12, c, 1, 6.4, (9207, 8852)),
        (12, 40.9, 1, 5.4, (8809, 8390)),
    ):
        angle = radians(180 / sides)
        for face, sign in zip(pair, (-1, 1)):
            boundary, *_, surface = refs(d[face])
            if face not in refs(shell) or not d[surface].startswith('PLANE('):
                raise ValueError(f'Expected planar side #{face}')
            points = set(vertices(boundary))
            if len(points) < 3 or abs(min(z for x, y, z in points) - z0) > 1e-8:
                raise ValueError(f'Unexpected boundary #{face}')
            want = flat + sign * width / 2
            error = max(abs(x*cos(angle) + y*sin(angle) - want) for x, y, z in points)
            print(face, 'plane distance (mm)', want, 'maximum vertex residual (mm)', error)
            if error > 1e-8:
                raise ValueError(f'Unexpected side position #{face}')


if __name__ == '__main__':
    inspect(Path(sys.argv[1]))
