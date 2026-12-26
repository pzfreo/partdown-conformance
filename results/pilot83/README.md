# Repeated bores and open frustums

> Historical results. See the [post-release retests](../main30aa.md) for updated issue assessments.

All six repeated bores passed at 1e-7. The six bottom openings and six
top openings failed on PartUp 0.2.5 with missing planar shell opening at
witness. All 72 primary programs matched. No shell export was produced.
The supplied point in each case is at the centre of a planar end disk
with strictly positive radius. The [generator](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/edits.rs)
limits the wall to at most a quarter of the smaller of the height and
the top radius divided by the ratio of slant length to height.

The [original control](frustum.part) has outer side 4r + 3z = 32.
The inner side at normal distance 1 is 4r + 3z = 27. With the top open,
the cavity spans heights 1 through 4 with radii 6 to 3.75. With the
bottom open, it spans heights 0 through 3 with radii 6.75 to 4.5.
Both cases have positive interior radii. The stock builds and both
openings fail. See [PartUp #101](https://github.com/pzfreo/partup/issues/101#issuecomment-8079861172).

~~~sh
sed '/cup =/d' results/pilot83/frustum.part >target/stock.part
sed 's/near(\[0, 0, 4\])/near([0, 0, 0])/' results/pilot83/frustum.part >target/bottom.part
"$PARTUP" build target/stock.part -o target/stock.step
"$PARTUP" build results/pilot83/frustum.part -o target/top.step
"$PARTUP" build target/bottom.part -o target/bottom.step
~~~
