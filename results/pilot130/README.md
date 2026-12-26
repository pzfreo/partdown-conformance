# Closed edges on crowns, walls and rings

> Historical results. See the [post-release retests](../main30aa.md) for updated issue assessments.

Take the first, middle and last sorted IDs in each of three groups.
The [crown vanes](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/posts.rs#L1967-L2002)
and [ring intersections](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/pairs.rs#L1981-L2021)
form the first group. The other groups are holes and rod roots on
[leaning](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/ride.rs#L212-L238)
or [turned walls](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/ride.rs#L635-L687).
The witnesses are on the original intersections. Keep each joint
selection in one operation.

Seven pilots passed at 1e-7. All 18 pilot files matched. Quiddity
could not complete either B15 classification batch for fillet-analytic-pairs-ring-ring-eb0fd9aacf0a5a73.
Both the global and near-blend batches returned an ambiguous point.
B1 and B14 passed at 1e-7. The measured volume was 3527.456201048 mm³
against 3527.456201050 mm³. The volume check cannot establish
membership at individual points.
[OCCT](comparison.json) exceeded the 60 second volume limit.
The four STEP exports matched byte for byte. This remains open, like
the [ring chamfer](../pilot128/README.md#open-comparison).

## Cross-drilled boss

The turned-wall hole returns an unsupported rolling-ball fillet after
the stock builds. See [PartUp #105](https://github.com/pzfreo/partup/issues/105)
and the original [boss](boss.part). Run in a clean directory.

~~~sh
cp results/pilot130/boss.part target/boss.part
sed '/foot =/d' target/boss.part >target/stock130.part
sed 's/0,4/0,6/g' target/boss.part >target/clear130.part
"$PARTUP" build target/stock130.part -o target/stock130.step
"$PARTUP" build target/clear130.part -o target/clear130.step
"$PARTUP" build target/boss.part -o target/boss.step
~~~

Only the final build fails. The radius 2 ball touches the plane z = 0
and the low rim at (10,0,1) with centre (10 + √3,0,2). Squared distance
to the rim is 3 + 1. At x ≤ 10, interior points of the ball satisfy
y² + (z − 2)² < 1. By the triangle inequality they are inside the
radius 3 drill at z = 4. Above the foot on the raised control, the
bore starts at z = 3 and leaves the ordinary contact at z = 2 intact.

Four of five [follow-ups](../round130/record.json) passed at 1e-7.
The other turned-wall hole hit the same loop containment error on
face 7. Its witness lies on the radius 8 foot and the hole bottom
at 3.25 − 2.5 = 0.75 is below the 1.5 round. All ten inputs matched.

Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot130/selection.ids target/p130 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
target/release/partdown-corpus run results/round130/selection.ids target/exp130 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
target/release/partdown-corpus second-opinion target/p130 target/secondp130
~~~

The [direct point comparison](ring-points.md) isolates reader faults
on the two ring finishes without altering the original timeouts.
