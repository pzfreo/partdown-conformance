# Surface normals, long Boolean chains and revolved arcs

**Retest** — [All seven half-apple cases passed](../../pilots/spindle/README.md) with the new Quiddity measurements. The original marks and independent controls follow.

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

[OCCT](../round66/occt.json) reached the 60 second limit while processing
the intersection in all seven cases. The [comparison](../round66/comparison.json)
contains 21 complete paired export hashes, verified against the primary
archive. No second B9 answer was obtained. A timeout on a recorded STEP
does not establish a compiler problem.

## Direct B9 replay on the seven timed-out intersections

[All 53 disputed samples](../round66/apple-points.json) include world coordinates,
zero-based indices, both readings and the independent answer. Each group
includes its intersection STEP SHA-256. The [probe](../../examples/apple_points.rs)
checks primary calls 0004, 0011, 0013 and 0014 and the interrupted secondary
call 0004 against the standalone intersection source and the same STEP bytes.
The interrupted call left its input and export on disk even though it did
not enter the completed comparison list.

In the [generator's local frame](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/conics.rs#L255-L297)
the arc runs from (0, −4) through (8, 0) to (0, 4). Rotation replaces
the radial coordinate by r = hypot(x, y). The box starts at the axis
plane with inward direction +x and extends 12 units along it and ±12
transversely. The solid fits inside those other five limits. Away from
the boundary the intersection therefore requires both x > 0 and
hypot(r − 3, z) < 5. The minimum absolute margin across either test
was greater than 0.00008, above the 1e-7 tolerance.

The formula agreed with Springcraft's oracle and direct OCCT 7.8.1
classification at all 7 × 4,096 [B9 points](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L5046-L5097).
Quiddity 0.7.3 returned 20 unknowns across all seven IDs, classified
26 interior points outside and seven exterior points inside. This
diagnostic continues past unknown answers to show the full extent.
The judge stops at an unknown. Keep all seven primary failures and
secondary timeouts under review pending a reader retest. The direct
probe skips mass properties and does not diagnose the timeout.

With the expansion recording above and the OCCT helper built, run the
following from the repository root. Reuse an existing second opinion
if available. Include every restarted secondary session directory.

~~~sh
target/release/partdown-corpus second-opinion target/repeat-round66 target/second66
cargo run --release --locked --example apple_points -- \
  target/repeat-round66/session-1/* target/second66/session-1/* >target/apple66.json
diff -u results/round66/apple-points.json target/apple66.json
~~~
