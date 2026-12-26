# Box, cone and torus constructors

The first, middle and last sorted IDs from each family and then 27
additional cases returned unsupported at the direct constructor gate.
All 36 require the constructor for operand A. The [evidence review](../../evidence/discovery/syntax-audit/constructors-and-batches.md)
explains why an extrusion or a revolution would test a different
operation. The judge did not send an operand for compilation.
These are B in the evidence ledger. Ordinary operands in other tests
can still use the judge's own stand-ins.

Replay both selections on PartUp 0.2.5 with the same worker flags.

~~~sh
target/release/partdown-corpus run results/pilot87/selection.ids target/p87 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round87/selection.ids target/r87 --normals --closest --screw --sweep --sweep-path
~~~
