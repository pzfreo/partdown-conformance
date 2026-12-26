# Leaning walls and rounded eaves

The [eave fillet](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/skew_eaves.rs#L863-L887)
can pass from a flat roof surface onto its tangent round. The
[eave chamfer](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/skew_eaves.rs#L1063-L1073)
ends on the adjacent wall planes. A square end would remove a
different wedge on leaning walls. The [crease](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/crease_lean.rs#L594-L603)
starts with two floor rounds and asks for the upright on the resulting
body. Each file retains the earlier edits and Springcraft's point
selectors. The compiler determines the extent of each finish.

Take the first, middle and last sorted IDs in each of the three families.
All nine pilots and 3 remaining cases passed at 1e-7. All 21 pilot files
and 7 expansion files matched the archived inputs. Replay on PartUp 0.2.5
with Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot95/selection.ids target/p95 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round95/selection.ids target/r95 --normals --closest --screw --sweep --sweep-path
~~~
