# Ring intersections, axis crossings and square holes

> The [axis crossing retests](../../pilots/axis/README.md) supersede two of the original conic verdicts. Both passed B18.

The [ring intersections](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/pairs.rs#L1981-L2024)
use a single length in two cases. Two need [two independent setbacks](../../evidence/solid-edit-gaps.md#chamfer-with-two-unequal-setbacks).
The [square hole](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/posts.rs#L1736-L1780)
takes an ordinary fillet in three cases and a conic blend in three.
The [contact calculation](../../pilots/conic-shoulders/README.md) rules out circular fillets for all three conic inputs.
A radius alone cannot supply the conic shape parameter. See the
[finish review](../../evidence/discovery/syntax-audit/README.md#argument-review-and-version-separation-25-december-2026-utc).

The two [circular arcs](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/conics.rs#L523-L548)
start and end on the axis and reach negative radius −dip between
them. The remainder of the profile reaches positive radius. A valid
refusal must recognise the crossing. Four other boundary descriptions
require rational conics and two require [periodic control splines](../../evidence/profile-gaps.md).
Those inputs never reached the compiler.

Use the first, middle and last sorted IDs per family. Four pilots and
two follow-ups passed, including both required refusals. Eleven
unsupported cases remain B. All seven pilot and five expansion files
needed for the complete requests matched the archived inputs. Five
partial stocks lacked the requested finish and stopped at negotiation.

Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot128/selection.ids target/p128 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round128/selection.ids target/exp128 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus second-opinion target/exp128 target/second128
~~~

## Open comparison

For chamfer-analytic-pairs-ring-ring-28972a50a0fcc67f Quiddity
reported an ambiguous STEP point at B15. [OCCT](../round128/comparison.json)
timed out on volume after 60 seconds. All four STEP exports compared
byte for byte with matching SHA-256 digests. The timeout gives no
classification evidence. Keep the primary failure and the secondary
timeout without attributing either to PartUp.

The [direct point comparison](../pilot130/ring-points.md) subsequently
isolated reader faults on this chamfer and its fillet counterpart.
