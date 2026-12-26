# Invalid box, cone and sphere dimensions

Each of the three groups has five requests. Use the first, middle and
last sorted IDs for the pilot. Springcraft B18 asks whether a direct
constructor declines an invalid size. The [constructor review](../../evidence/discovery/syntax-audit/constructors-and-batches.md)
found no evidenced direct operation in either language version. A
refusal from an extrusion, turned profile or sculpt would answer a
different question.

For the nine pilots and six remaining cases the original judge stopped
at the capability check. No compiler rejection is inferred. All 15
remain B. Together with the [15 refusal passes](../pilot89/README.md)
these account for all 30 invalid-size cases.

~~~sh
target/release/partdown-corpus run results/pilot91/selection.ids target/p91 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round91/selection.ids target/r91 --normals --closest --screw --sweep --sweep-path
~~~
