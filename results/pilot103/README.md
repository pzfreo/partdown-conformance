# Required refusals on complete Partdown 2 inputs

> Historical results. See the [post-release retests](../main30aa.md) for updated issue assessments.

For each family take the first, middle and last sorted IDs with complete
programs. The remaining 20 such IDs form the expansion. [Round 104](../pilot104/README.md)
reviews the inputs that lack complete programs. All 12 pilot and 28
expansion sources matched the standalone files.

* [Invalid constructions](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L9532-L9565)
  include four bow ties with diagonals meeting at (s/2,s/2), four
  rectangles straddling a revolution axis and four screws with pitch
  below the profile height. All 12 received required refusals.
* [Invalid points](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L9843-L9868)
  put the witness at the centre of the box lid. Its distance to any
  edge is at least half the lesser side. All eleven stocks built and
  both kinds of edge finish returned no edge at the supplied point.
* [Curved crossings](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L478-L505)
  include three line–arc intersections and three retraced arcs.
  In units of k the segment from (0,0) to (0.3,0.4) crosses the
  semicircle at parameter 0.48. The circular paths run from 0 to
  1.2π, reverse to 0.8π and then advance to 2π. The shared sector is
  traversed three times. PartUp detected a crossing but explicitly
  declined all six as unsupported. [B18](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L4626-L4643)
  gives no credit for that diagnostic. The compiler issue concerns
  classification only. See [#103](https://github.com/pzfreo/partup/issues/103)
  for the independent [arch](cross.part) and [quadrant](retrace.part)
  controls, proofs and commands.

Before the harness correction two bow-tie pilots were marked unsupported
because the CLI prefixes these messages with `invalid input:` outside the
kernel. The worker now recognises that precise crossing diagnostic with
two finite coordinates on a direct extrusion or revolution. The new
judge run gave six pilot passes and 17 expansion passes. No STEP is
expected from the refused operations. Replay on PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot103/selection.ids target/p103 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round103/selection.ids target/r103 --normals --closest --screw --sweep --sweep-path
~~~
