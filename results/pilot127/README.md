# Curved sweep caps and axis tangency

> All three parabolic tangencies passed the [symmetric arch retest](../../pilots/parabolic/README.md). The periodic and sweep requests remain open.

The [radius 2 pipe](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/splines.rs#L3987-L3998) uses a cubic Bézier
with control vertices (0,0,0), (0,0,5), (2,1,10), (6,2,12).
Its initial tangent is vertical and the final one is parallel to
(4,1,2). A straight twist cannot express that transport. A path
interpolating the control vertices would not preserve this curve.
Three of the eleven [cap finishes](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/splines.rs#L4421-L4439) additionally
require unequal setbacks.

Only the six remaining [axis tangencies](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/conics.rs#L437-L474)
are included. Three require rational conics and three require periodic
splines. See [the profile review](../../evidence/profile-gaps.md).
The earlier six complete programs keep their original marks.

Use the first, middle and last sorted remaining IDs in each family. All
nine pilots and 8 follow-ups returned unsupported. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot127/selection.ids target/p127 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round127/selection.ids target/exp127 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
