# Surface normals, long Boolean chains and revolved arcs

For each family use the first, middle and last ID in sorted order. On
PartUp 0.2.5 and Quiddity 0.7.3 all nine pilots passed at 1e-7. All 53
checked-in programs matched their compiled inputs by SHA-256.

The normal probes cover a rotated sphere, a torus and a spherical cut at
a box corner. B30 checks directions on the exported solid, including the
inward-facing surface of the cut. Quiddity maps each point to surface
parameters and checks trimmed face membership and finite incident edges.
Where the oriented normals disagree there is no unique normal. A cylinder
control checks the side, both caps, rim, interior and exterior. OCCT reads
the same control export independently.

The other two families use Springcraft's supplied constructions for the
operands. The nested Booleans keep their original order. Circular arc
profiles retain their through points in each revolution.

Run from the repository root with the supplied compiler and release binaries.

~~~sh
target/release/partdown-corpus run results/pilot66/selection.ids target/repeat-pilot66 --normals
target/release/partdown-corpus run results/round66/selection.ids target/repeat-round66 --normals
~~~

## Expansion

All 295 expansion sources matched. All 40 normal queries passed B30, all
20 long chains passed and nine of 16 revolutions passed. Quiddity returned
an ambiguous point in B9 for seven revolutions. These seven share the
radius-five arc centred at (3, 0). One other case with this profile passed.
All eight with centre (−3, 0) passed. The profile alone does not establish
a cause. Preserve the [raw marks](../round66/record.json).

[OCCT](../round66/occt.json) reached the 60 second limit while reading
the intersection in all seven cases. The [comparison](../round66/comparison.json)
contains 21 complete paired export hashes, verified against the primary
archive. No second B9 answer was obtained. A timeout on a recorded STEP
does not establish a compiler problem.
