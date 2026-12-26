# Closing deleted faces, invalid edits and bore walls

[Deletion](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/faces.rs#L399-L426) requires continuing adjacent surfaces
into the gap. All 18 stocks now have programs following the
[clipped sketch retest](../../pilots/clipped/README.md). Face deletion remains open.
[Bore thickening](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/faces.rs#L261-L294) returns the swept material only.
For a cylindrical bore the outward normal points toward the axis,
so a positive thickness t reduces its radius from R to R − t.

The [invalid edits](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L9622-L9710) include five each of
two-distance chamfers, variable fillets and per-edge round and bevel
limits, plus ten face offsets. One group requests d1 greater than the
width of the named face. Substituting a uniform cut would test a
different invalid input. [Face operations](../../evidence/solid-edit-gaps.md)
and [edge arguments](../pilot119/README.md) leave the original requests
open. The [version 3 probes](../../pilots/v3/README.md) do not confirm
distance order. Unsupported inputs earn no refusal credit.

Use the first, middle and last sorted IDs in each family. All
nine pilots and 51 follow-ups stopped before compilation. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot121/selection.ids target/p121 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round121/selection.ids target/exp121 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
