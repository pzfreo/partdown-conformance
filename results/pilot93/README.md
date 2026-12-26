# Curvature on boxes, cylinders and drilled boxes

The [original B37 judge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3526-L3568)
asks for ordered principal curvatures at the closest boundary point.
The [generator](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/drawing.rs#L7-L36)
uses six types of stock, five IDs each. Take the first, middle and
last sorted IDs per type. [Round 94](../pilot94/README.md) covers
the other three types.

Only A goes into the standalone file. The direct cylinder is a
[two-station tube](../../evidence/discovery/syntax-audit/cylinders.md).
Springcraft supplies the box extrusion and the original drilled-box
difference. The worker receives the probes separately after export.
It asks Quiddity for the nearest point among trimmed surface projections,
bounded edge projections and vertices, even for an interior point.
It checks incident outward normals for a crease. Neither source
dimensions nor the judge's answers are available to the reader.

Principal curvature here is the rate of change of the outward normal
per unit distance along a principal direction. The plane gives zero
in both directions. A cylinder's normal is constant along its axis and
turns by dθ over arc length r dθ. The ordered values are (1/r, 0) on
its exterior and (0, −1/r) in a bore. The radius and orientation come
from the exported STEP. The [analytic cylinder test](../../tests/cli.rs)
checks both readers on the same export, including a crease and points
inside and outside the cylinder. OCCT remains diagnostic only.

All nine pilots and six remaining IDs passed at 1e-7 on PartUp 0.2.5
with Quiddity 0.7.3. All 15 standalone files matched byte for byte.

~~~sh
target/release/partdown-corpus run results/pilot93/selection.ids target/p93 --normals --closest --screw --sweep --sweep-path --cylinder --curvature
target/release/partdown-corpus run results/round93/selection.ids target/r93 --normals --closest --screw --sweep --sweep-path --cylinder --curvature
~~~
