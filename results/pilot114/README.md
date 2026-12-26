# Equal setbacks on curved surfaces

Keep the [off-axis pair](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/pairs.rs#L1546-L1570) and the [turned rim](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L426-L490)
in their input frames. A single distance specifies both setbacks.
For the [tee](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/curved.rs#L1616-L1640), this subset uses 1 mm on each
side of the selected junction. The two-point tube fixes the axis,
radius and ends. It leaves seam placement to the compiler. The
[protocol](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/model.rs#L154-L159)
defines the cylinder about frame Z. These marks do not certify any
particular STEP seam position.

Select only the complete Partdown 2 inputs. See [round 115](../pilot115/README.md)
for the bevels with distinct setbacks.

Take the first, middle and last sorted IDs per family. Use the
[direct cylinder](../../evidence/discovery/syntax-audit/cylinders.md)
with PartUp 0.2.5 and Quiddity 0.7.3.

Pilot passes included 9 at 1e-7. All 18 standalone files matched the archived inputs.

Expansion passes included 2 at 1e-7. All 4 standalone files matched the archived inputs.

~~~sh
target/release/partdown-corpus run results/pilot114/selection.ids target/p114 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round114/selection.ids target/exp114 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
