# Assembly interference, projections and planar sections

**Section review** — [Primary and secondary results](../sections.md) supersede the original pilots below.

**Projection update** — [All 30 projected models](../projections.md) now have primary measurements.

**Update, 26 December** — [Harness measurements pending](../measurements.md) supersedes the original evidence diagnosis for sections, projections, assemblies and displays below.

All 30 [assembly retests](../../pilots/assemblies/README.md) passed. See the [three repeats](assembly/record.json) and [27 repeats](../round116/assembly/record.json).

## Original investigation

The [assembly judge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3872-L3948) needs both shared volume and gap
for pairs of placed solids. The [public examples and controls](../../evidence/discovery/syntax-audit/assembly-checks.md)
show collision and clearance predicates. For a 4 mm cube shifted 3 mm
along one axis the overlap is 16 mm³. A yes or no collision result does
not supply this value.

[Projections](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L541-L550) need hidden-line geometry seen along
a specified direction. [Sections](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L741-L752) need ordered
curve samples joining into closed loops at the requested chord error.
The [public survey](../../evidence/discovery/syntax-audit/assembly-checks.md#other-requested-outputs)
has no direct mapping for these full outputs. Quiddity 0.7.3 in this
harness supplies neither measurement. These are open language and
measurement questions. A STEP export by itself settles neither.

Use the first, middle and last sorted IDs in each family. All
nine pilots and 81 follow-ups stopped before compilation. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot116/selection.ids target/p116 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round116/selection.ids target/exp116 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
