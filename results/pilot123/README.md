# Conic profiles before a fillet

> The [clipped sketch retest](../../pilots/clipped/README.md) supersedes the six groove results below. All six passed. The [parabolic path retest](../../pilots/parabolic/README.md) supersedes all twelve bowed walls. All twelve passed.

Each of the six [groove meridians](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/bodies.rs#L439-L466) contains an
elliptical arc with weight cos((t1 − t0)/2). A complete ellipse does
not encode the individual arc. Both [bowed-wall families](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/bowed.rs#L195-L211)
use the quadratic with control vertices (10,0), (10.9,5), (10,10)
and weight 1. Its midpoint is (10.45,5), so interpolating the middle
control vertex would change the wall by 0.45 mm there. The [profile
review](../../evidence/profile-gaps.md) leaves both requirements open.
All reports identify the rational conic while making the base.
An operand may build before the complete base is declined.

Use the first, middle and last sorted IDs in each family. All
nine pilots and 9 follow-ups returned unsupported. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot123/selection.ids target/p123 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round123/selection.ids target/exp123 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
