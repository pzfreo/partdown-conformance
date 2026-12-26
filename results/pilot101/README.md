# Shell openings on a step and a conical base

> Historical results. See the [post-release retests](../main30aa.md) for updated issue assessments.

All eight [leaning steps](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/edits.rs#L563-L590)
passed at 1e-7. The opening witness lies halfway along the horizontal
ledge and halfway through the extrusion.

All four [open cones](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/edits.rs#L390-L405)
were refused on PartUp 0.2.5 with missing planar shell opening at
witness. Each supplied point is the centre of a planar disk. For
radius R and height H the cavity apex at H − t√(R²+H²)/R is positive
because t ≤ 0.18 min(R,H).

Reproduce with the original [control](cone.part). The stock builds,
then the opening fails. In a meridian plane the outer side is
4r + 3z = 24. The inward unit offset is 4r + 3z = 19, since the
normal has length five. The interior therefore opens at radius 19/4
and ends at height 19/3. The witness is at the centre of the outer
disk of radius 6. This extends [PartUp #101](https://github.com/pzfreo/partup/issues/101#issuecomment-8080820822)
on the published binary. The issue is closed upstream. No post-release
fix is credited without a binary retest.

~~~sh
sed '/hood = shell/d' results/pilot101/cone.part >target/cone-stock.part
"$PARTUP" build target/cone-stock.part -o target/cone-stock.step
"$PARTUP" build results/pilot101/cone.part -o target/cone.step
~~~

Take the first, middle and last sorted IDs in each of the three families.
All 18 pilot files
and 6 expansion files matched the archived inputs. Replay on PartUp 0.2.5
with Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot101/selection.ids target/p101 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round101/selection.ids target/r101 --normals --closest --screw --sweep --sweep-path
~~~
