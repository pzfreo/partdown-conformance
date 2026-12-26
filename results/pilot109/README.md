# Rod roots, hole rims and a nearly parallel cut

[The rod and bore](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/curved.rs#L1989-L2037) use the same horizontal axis
and radius 2.5. On the block the exposed rod length is 5 and the
added volume before rounding is 31.25π. Preserve the union or difference
and select on the resulting solid.

[The tilted hole](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/hair.rs#L79-L110) is nearly parallel to the cutting
plane. At height z the axis shifts by (z − 2) tan θ. Keep both endpoints
at full precision. The upstream judge integrates the circular segment
after accounting for the section's stretch by 1/cos θ.

Take the first, middle and last sorted IDs per family. Use the
[direct cylinder](../../evidence/discovery/syntax-audit/cylinders.md)
with PartUp 0.2.5 and Quiddity 0.7.3.

Pilot passes included 9 at 1e-7. All 36 standalone files matched the archived inputs.

~~~sh
target/release/partdown-corpus run results/pilot109/selection.ids target/p109 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
