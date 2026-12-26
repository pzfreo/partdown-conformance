# Shafts, machined and molded parts

Use the first, middle and last IDs in each sorted group of
[shafts, machined and molded parts](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts.rs#L1117-L2391).
All nine pilots and four [follow-ups](../round132/record.json) passed
at 1e-7. The 35 and 12 cumulative Partdown inputs matched respectively.

The [plate cam](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts.rs#L2347-L2366)
needs a periodic cubic through 16 spans with uniform knots. At a
span boundary its position is (P₀ + 4P₁ + P₂)/6. Passing P₁ as an
interpolation point would move the boundary. The [public spline
review](../../evidence/profile-gaps.md#periodic-splines) leaves
control and knot semantics open. Keep B.

Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot132/selection.ids target/p132 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
target/release/partdown-corpus run results/round132/selection.ids target/exp132 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
~~~
