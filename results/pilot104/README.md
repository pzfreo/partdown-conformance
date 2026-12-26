# Invalid requests with incomplete language evidence

Use the first, middle and last sorted IDs per family left after [round
103](../pilot103/README.md). All nine pilots and 18 follow-ups stopped
before building any program. These are B pending public evidence. An
unsupported request cannot earn the judge's required refusal.

| Cases | Request and unresolved semantics |
|---:|---|
| 4 | [Invalid torus](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L9566-L9570) with minor radius twice the major radius. The [constructor survey](../../evidence/discovery/syntax-audit/constructors-and-batches.md) found no direct torus constructor. |
| 10 | Four [outside holes](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L9571-L9579) and six [crossing loops](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L515-L540) require an ordered raw boundary list. Subtracting sketch regions would discard the outside circle or clip the crossing wires before validation. |
| 7 | A point above a box lid selects no face. The [offset survey](../../evidence/solid-edit-gaps.md) leaves the requested face displacement by point unresolved. |
| 3 | Each [450° arc](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L506-L514) must revisit its first quadrant as a single segment. End and through points on one circle do not specify an extra turn. |
| 3 | The [periodic spline](../../evidence/profile-gaps.md) needs its original knots and control vertices for the figure eight. Interpolating sampled points would change the boundary. |

For these raw constructor requests use `--raw-profiles` to apply the
same boundary check as the standalone writer. It declines multi-loop
extrusions and revolutions before sketch subtraction. Keep the normal
region mode for operations that explicitly use constructed regions.
The worker records the mode with each session. Replay on PartUp 0.2.5
and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot104/selection.ids target/p104 --normals --closest --screw --sweep --sweep-path --raw-profiles
target/release/partdown-corpus run results/round104/selection.ids target/r104 --normals --closest --screw --sweep --sweep-path --raw-profiles
~~~
