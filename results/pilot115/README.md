# Two distances on each curved junction

The remaining four off-axis pairs, three tees and four turned rims
need two distinct setbacks and a specified face. For example the
[tee](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/curved.rs#L1616-L1633) asks for 1 and 0.5 mm. A single 1 mm
setback changes the section even if the witness is exact.
[Round 114](../pilot114/README.md) covers the equal-distance subset.
The [version 3 preview](../../pilots/v3/README.md#preview-after-025)
describes a named cap. It leaves the ordering on these curved surfaces
and point selection of the reference face unverified.

Use the first, middle and last sorted remaining IDs in each family. All
nine pilots and 2 follow-ups stopped before compilation. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot115/selection.ids target/p115 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round115/selection.ids target/exp115 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
