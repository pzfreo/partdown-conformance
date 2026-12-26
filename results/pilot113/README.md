# Unequal setbacks and noncircular profile requirements

[Round 112](../pilot112/README.md) covered the complete inputs. The
remaining three half cylinders and five surface-pair chamfers need
[separate setbacks and a reference face](../../evidence/solid-edit-gaps.md#chamfer-with-two-unequal-setbacks).
The three half cylinders already have separate [version 3 probes](../../pilots/v3/README.md).
Neither the curved-face distance convention nor the reference-face
selector has independent dimensional confirmation there.

Six fillet stocks use two each of [periodic control splines and rational
conics](../../evidence/profile-gaps.md) and [Gⁿ sections](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/kinds.rs#L185-L205).
The latter carry their own rational parameterisation. A fitted path
through samples would change the surface before the fillet.

Use the first, middle and last sorted remaining IDs in each family. All
nine pilots and 5 follow-ups stopped before compilation. They remain
B pending evidence. Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot113/selection.ids target/p113 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round113/selection.ids target/exp113 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
