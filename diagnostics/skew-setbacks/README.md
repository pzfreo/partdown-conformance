# Two setbacks on a curved joint

Run `python3 diagnostics/skew-setbacks/sections.py` offline. The 14 rows
contain input data from Springcraft 3.1.1, seed 1, restricted to the
remaining analytic ChamferTwo joints. Fields are case ID, edge witness,
setbacks on A and B, and Boolean stock. To extract them, iterate
`generate::cases(1)` over these IDs, taking the first point, size and
first radius of the ChamferTwo action in the exact chain, and
`case.a.to_json()`. There are no judge answers or STEP measurements here.
See the [contact definition](../../upstream/suite/src/generate/pairs.rs#L788-L823).

At edge point q with outward normals n and m, the normal section is
spanned by n and the normalized projection u of m onto A's tangent
plane. In that plane a chord of length d on A ends at

    q + d (u cos θ + n sin θ).

Solve A's implicit equation for θ near zero by bisection. Exchange
the faces for the second chord, reversing u for the tool of a
difference. The signs select the retained parts of the two faces.
Check both face residuals, retained sides and lengths. Repeat at a
second point found by stepping 0.25 mm along the edge tangent and
projecting to the intersection using both surface gradients.

The distance between these contacts changes in **every** row. The
smallest observed change exceeds 0.00019 mm. A fixed normal section
transported by rigid motions preserves length, including in a
revolution. Consequently a single such section cannot reproduce these
rulings. A scalar symmetric chamfer would also contradict dA = 2 dB.
This does not exclude other constructions with independently moving
contacts.

The [December survey](../../evidence/discovery/dec25/README.md) and
earlier snapshots yielded 5,824 distinct Partdown 2 texts by SHA-256.
Ignoring quoted strings and line comments and splitting only at
top-level commas gave 203 two-argument chamfer calls (including two
indexed scalar choices) and two with the [run_on option](../run-on/issue.md).
None demonstrated unequal setbacks or control of both contact curves.
The current gap is insufficient language evidence. No score changes.
