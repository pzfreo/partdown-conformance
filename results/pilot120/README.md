# Sections on a face, through an axis and near a crest

**Section review** — [Primary and secondary results](../sections.md) supersede the original pilots below.

**Pilot update** — [Six Quiddity section attempts](../../pilots/mirror-sections/README.md) missed B35.

**Update, 26 December** — [Harness measurements pending](../measurements.md) supersedes the original evidence diagnosis for sections, projections, assemblies and displays below.

The [section protocol](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L741-L752) requires closed curves
within a chord tolerance. An [axial cut](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/asked.rs#L50-L90) of the
radius 5, height 10 cylinder should have a 10 × 10 rectangular
boundary. The [sphere cut](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/asked.rs#L117-L137) has section radius
√(25 − d²), which stays positive even at d = 4.999. A coincident
face can require the full outline across a step. Neither an area
measurement nor a clipped solid supplies these curve sequences.
See [round 116](../pilot116/README.md) for the evidence boundary.

Use the first, middle and last sorted IDs in each family. All
nine pilots and 4 follow-ups stopped before compilation. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot120/selection.ids target/p120 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round120/selection.ids target/exp120 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
