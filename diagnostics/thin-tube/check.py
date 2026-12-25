"""Non-scoring analytic ray separations for the sleeve and both B9 traces."""
import ast
from math import hypot, sqrt
from pathlib import Path
import re

# Direction data from haecceity 0.7.3 classify.rs (see README).
directions = [
    [.5773,.6123,.5401], [-.4364,.8018,.4082], [.7071,-.3015,.6396],
    [-.6247,-.5217,-.5812], [.2673,.5345,-.8018], [.9012,.1234,-.4153],
    [-.1111,-.9333,.3412],
]


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def check(label, p, z, r, h):
    axial = dot(p,z)
    radial2 = dot(p,p)-axial**2
    assert 0 < axial < h and radial2 < r*r
    gaps = []
    for vector in directions:
        d = [v/hypot(*vector) for v in vector]
        a = 1-dot(d,z)**2
        b = dot(d,p)-axial*dot(d,z)
        # Positive roots of |(p+td) perpendicular to z|^2 = R^2.
        t = [(sqrt(b*b+a*(R*R-radial2))-b)/a for R in (r,r+.0001)]
        assert all(0 < axial+x*dot(d,z) < h for x in t)
        assert 0 < t[1]-t[0] < .0008
        gaps.append(t[1]-t[0])
    print(label, 'radius', sqrt(radial2), 'height', axial, 'largest gap', max(gaps))


check('sleeve', [0,0,10], [0,0,1], 3, 20)
cases = Path(__file__).resolve().parents[2]/'observed/families/coverage/round69/cases'
for suffix,point in [
    ('d3971312fb012d5d', [-1.8649914492358262,3.934148185530021,3.643748279992038]),
    ('eadc16d7a17acb02', [.015599796737234328,4.352461393755361,.13246768970772216]),
]:
    plate = cases/('clear-inside-the-box-'+suffix)/'01-extrude.part'
    origin,z,x = map(ast.literal_eval,re.findall(r'\[.*?\]',plate.read_text().splitlines()[2]))
    check(suffix, [a-b for a,b in zip(point,origin)], z, 2, 8)
