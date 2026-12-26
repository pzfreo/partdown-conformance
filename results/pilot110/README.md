# Constant post rounds, sloping rims and open shells

> Historical results. See the [post-release retests](../main30aa.md) for updated issue assessments.

The [post feet](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/posts.rs#L1639-L1700) are selected on the union of the
post and the sphere. Keep all the points in a single constant-radius
finish. For [sloping rims](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rims.rs#L920-L982), preserve the upstream
oblique block and original extrusion for each boss or through hole.
The witness belongs on their intersection with the inclined face.

For [open shells](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L7272-L7346)
the opening is at the top centre. At thickness t the cavity height
is H − t. Its section is (W − 2t)(D − 2t) for a box and π(R − t)²
for a cylinder. Subtract the cavity volume from the stock volume
to check the direction of the wall.

Select only the complete Partdown 2 requests for this round.

The [original cup](cup.part) isolates a missing planar shell opening
on a direct tube. Build using PartUp 0.2.5 in a fresh directory.

~~~sh
sed '/cup =/d' results/pilot110/cup.part >target/stock110.part
sed 's/near(\[0,0,12\])/near([1,0,12])/' results/pilot110/cup.part >target/inside110.part
"$PARTUP" build target/stock110.part -o target/stock110.step
"$PARTUP" build results/pilot110/cup.part -o target/cup110.step
"$PARTUP" build target/inside110.part -o target/inside110.step
~~~

Only the stock builds. Both points are in the plane z = 12 at
distances 0 and 1 from the axis, strictly inside the radius 5 disk.
The hollow cup should have volume π(25 × 12 − 16 × 11) = 124π mm³.
The bottom, outside, lip, inside and cavity floor have combined area
π(25 + 120 + 9 + 88 + 16) = 258π mm².
Reported in [PartUp #101](https://github.com/pzfreo/partup/issues/101#issuecomment-8081160664).

Take the first, middle and last sorted IDs in each complete-program
subset. Eight pilots and 14 expansion cases passed at 1e-7. The other
pilot and four expansion cases were all open cylinders with the exact
diagnostic above. All 18 pilot and 36 expansion files matched the CLI
inputs. The [remaining requests](../pilot111/README.md) are separate.

Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot110/selection.ids target/p110 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round110/selection.ids target/exp110 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
