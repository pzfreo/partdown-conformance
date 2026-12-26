# Teeth, twisted profiles and inserts

Take first, middle and last sorted IDs in each group. Seven gears or
meshing pairs stop at [weighted flank segments](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts.rs#L499-L648).
Their tangent intersections and individual weights define the tooth.
The [profile review](../../evidence/profile-gaps.md#rational-conics)
does not establish how to specify these noncircular segments.

The rack, sprocket and timing pulley passed at 1e-7. The third group
requires [gear twist](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts.rs#L715-L740)
or [opposite knurl twists](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts/fasteners.rs#L434-L515).
A straight path alone leaves the section rotation unspecified. For
example the left gear turns −0.34641 radians along its axis. The
[public sweep examples](../../evidence/discovery/README.md) do not
establish prescribed rotation along a line. Both inserts stop after
two stock programs. All 14 pilot inputs matched. Record these gaps
as B, including the right gear that needs both a conic and twist.

All four [follow-ups](../round133/record.json) stopped before a
compiler call at the same rational conic requirement. In total three
passed and ten remain B.

Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot133/selection.ids target/p133 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
target/release/partdown-corpus run results/round133/selection.ids target/exp133 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
~~~
