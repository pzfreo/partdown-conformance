# Existing-solid transformations

[The audit](../../evidence/discovery/syntax-audit/paths-and-matrices.md)
checks the supplied matrix of every request. These include 40
similarities, 30 affine stretches and 32 joins requiring a reflected
operand. Every matrix mixes coordinate axes. Named planes or principal
mirror offsets alone cannot supply the requested existing-solid edit.
The original judge also requires the transform capability before its
mirror helper can run.

The first, middle and last sorted IDs in each family and then the
other 93 requests returned unsupported before any modelling operation.
No compiler failure is inferred. All 102 remain B pending evidence of
the complete operation in Partdown 2 or 3.

Replay both selections on PartUp 0.2.5 with the same worker flags.

~~~sh
target/release/partdown-corpus run results/pilot86/selection.ids target/p86 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round86/selection.ids target/r86 --normals --closest --screw --sweep --sweep-path
~~~
