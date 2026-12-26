# Two-distance bevels on curved faces

The four [bored balls](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/bodies.rs#L376-L411) and ten [elliptical
drums](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rims.rs#L435-L464) specify which face receives the first setback.
Three drums have [separate version 3 probes](../../pilots/v3/README.md).
The [other eight stocks](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/splines.rs#L4738-L4769) also require exact
periodic splines with knots. Neither the single-distance call nor
selection by position can assign different setbacks to the two faces.
The judge stopped at capability negotiation for all 22 requests.

Use the first, middle and last sorted IDs in each family. All
nine pilots and 13 follow-ups returned unsupported. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot125/selection.ids target/p125 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round125/selection.ids target/exp125 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
