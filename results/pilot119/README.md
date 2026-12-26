# Distinct sizes at shared corners

The [two protocol operations](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L416-L434) assign one size
to each selected edge chain in a single call. This includes the
[short edges](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/hard.rs#L472-L518) and both uneven-corner families.
A later call would select on already edited stock. The [argument
review](../../evidence/discovery/syntax-audit/README.md#argument-review-and-version-separation-25-december-2026-utc)
found list indexing that yields a scalar. The version 3 two-distance
bevel assigns sizes to faces of the same edge, a different association.

Use the first, middle and last sorted IDs in each family. All
nine pilots and 43 follow-ups stopped before compilation. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot119/selection.ids target/p119 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round119/selection.ids target/exp119 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
