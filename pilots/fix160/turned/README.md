# Small rotations of spline prisms

26 December 2026 UTC. Partdown 2 on the [57c7ebded binary](../README.md#reproduction).
The diagnostics below are independent of the judge. They do not replace
a benchmark input. Both use the [four-station rule](../../../evidence/discovery/dec26/knob/README.md).

## A rejected corner · [PartUp #169](https://github.com/pzfreo/partup/issues/169)

The [original difference](../../../suite/cases/spline-prisms-5047af56fefb81d4/difference.part)
uses two copies of the same periodic outline. [Springcraft](../../../upstream/suite/src/generate.rs#L4688-L4731)
turns the second by one microradian about Z and raises it by
1.95054161052103 mm. PartUp says the solid passes through itself at
(4.106317, −3.068731, 1.950542).

[The sectional check](check.mjs) verifies the rotation and strict convexity
of the control polygons enclosing the origin. Each cubic B-spline also
encloses the origin here. Each span's four successive source controls
are within one open half-plane through zero and the control polygon
winds once. Thus the convex spline can be followed by polar angle.
The check brackets radial order changes with 32 and 256 subintervals
per span, then refines the crossings. Both searches find four, including
(4.1063172403, −3.0687314929) at the reported cut elevation. The smallest
absolute sine between unit tangents at these crossings exceeds 1.6e-7.

Integrating (x dy − y dx)/2 over the exposed cubic arcs gives about
0.00000674971 mm² left in the overlap layers. With the full footprint
below the tool, estimated volume is 116.204945629 mm³. The reverse
difference has equal volume because the operands have equal volume.
The archived Quiddity reading is 116.204945613 mm³. Sampling can miss
pairs of roots. This is a numerical cross-check only.

The original [corner diagnostic](corner.part) uses one cubic per
operand, two-decimal sketch coordinates, different closing vertices and
integer heights. [The local calculation](corner.mjs) finds the transverse
crossing (4.103006392, −3.071010575) exactly where the compiler reports
a self-intersection to six places. The absolute sine is about 1.438e-6.
The wall distances a,b (negative inside) and w = z − 2 are independent
local coordinates. The regularized difference occupies a ≤ 0 and
(b ≥ 0 or w ≤ 0). The shared vertex is required. PartUp declines the
build at 11:3. The original case retains its unsupported mark.

## Missing material · [PartUp #168](https://github.com/pzfreo/partup/issues/168)

The separate [lens](lens.part) builds successfully. On each half the
station chords have length 500 mm. Uniform parameter spacing therefore
gives x = 100(31t − t³)/12 and upper y = 50(9 − t²) for −3 ≤ t ≤ 3.
The lower curve reflects the upper about the x axis. The area integral
of 2y dx is 768,000 mm².

At t = −2 the upper boundary is (−450,250). The point
P = (−450,249.99994,5) lies strictly inside the stock. The upper graph
is concave since dx/dt is positive and dy/dx = −12t/(31 − 3t²)
decreases with t. In tool coordinates P has u ≈ −449.9997500 and
v ≈ 250.0003900. It lies above the supporting tangent
v = 250 + (24/19)(u + 450) by over 0.0000742 mm vertically.
P survives subtraction, as does the column up to z = 8.

| STEP export | Quiddity 0.7.3 volume (mm³) | OCCT 7.8.1 classification of P | OCCT upper z (mm, rounded) |
|---|---:|---|---:|
| [Stock](stock.part) | 6143999.999999999 | Inside | 8 |
| [Tool](tool.part) | 6144000.000000003 | Outside | 10 |
| [Difference](lens.part) | 1536000.0 | Outside | 2 |

The volume of the exported result equals the lower two millimetres alone.
Its centroid is at z = 1 mm. OCCT confirms the missing height. Neither
reader supplies the expected classification. That follows from the tangent.

## Reproduce from the repository root

Set PARTUP to the pinned binary and OUT to a fresh directory.
The last build currently exits with an invalid result diagnostic.

~~~bash
d=pilots/fix160/turned
node "$d/check.mjs"
node "$d/corner.mjs"
for item in stock tool lens; do
  p="$OUT/$item.step"
  "$PARTUP" build "$d/$item.part" -o "$p"
  target/release/examples/inspect_export "$p"
  printf '%s\n' "$p" 'classify 1e-7 1 -450 249.99994 5' "$p" bounds | target/release/occt-measure
done
"$PARTUP" build "$d/corner.part" -o "$OUT/corner.step"
~~~
