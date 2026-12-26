# Leaning walls and tangent decks

[The post](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/sunk_post.rs#L604-L645) is parallel to the wall with radius
2 and axis distance 1. In a normal section the contact chord has
length 2√3. [The hole](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/sunk_hole.rs#L146-L183) removes the same rod
from the complementary stock. The three edge witnesses select concave
edges on the post and convex edges on the hole.

[The deck](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/deck_rod.rs#L367-L401) has section y² + (z + 10)² = 100.
At y = z = 0 the upper branch has zero slope, so the rod's foot
continues tangentially from the flat. Keep the original selection
across the junction.

Take the first, middle and last sorted IDs per family. Use the
[direct cylinder](../../evidence/discovery/syntax-audit/cylinders.md)
with PartUp 0.2.5 and Quiddity 0.7.3.

Pilot passes included 9 at 1e-7. All 18 standalone files matched the archived inputs.

~~~sh
target/release/partdown-corpus run results/pilot107/selection.ids target/p107 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
