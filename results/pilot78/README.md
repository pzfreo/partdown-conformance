# Planar shell openings on a bored or rounded cap

> Historical results. See the [post-release retests](../main30aa.md) for updated issue assessments.

The [nine pilots](record.json) gave four passes and five refusals.
The [28 other cases](../round78/record.json) gave ten passes and 18
refusals. All 94 primary programs matched. PartUp 0.2.5 reported
`kernel: missing planar shell opening at witness` for 20 fillet chains and
three bored plates. All eight stepped shells and six boxes with two
openings passed at 1e-7. No shell STEP existed to measure on a refusal.

The [chain](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/chains.rs#L426-L462)
uses four upright fillets. The centre of the upper cap stays interior
since each corner radius is less than half the smaller side. In the
[bored variant](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/faces.rs)
the local witness (1,1,2) lies on the 10 by 4 cap one unit from its
nearest outer edge. Its distance from the bore axis at (5,2) is √17,
greater than radius 1. A rigid placement preserves these distances.
This variant has only one opening despite the family name.

## Independent controls

[PartUp #101](https://github.com/pzfreo/partup/issues/101) records both
original controls. The [bored plate](bored.part) has a 16 by 12 base
with a through bore of radius 2. The top witness is three units from
both the bore and nearest outer edge. The wall leaves a radius 3 sleeve.
Material volume is 6(192 − 4π) − 5(140 − 9π) = 452 + 21π mm³.

On the [rounded tray](rounded.part) the witness is six units from the
nearest edge. The inner corner radius is 1. The volume equals
6(192 − 4(4 − π)) − 5(140 − (4 − π)) = 376 + 19π mm³.
Both stocks built. Adding the final shell line gave the same diagnostic.

~~~sh
for name in bored rounded
do
  sed '/tray = shell/d' "results/pilot78/$name.part" >"target/$name-stock.part"
  "$PARTUP" build "target/$name-stock.part" -o "target/$name-stock.step"
  "$PARTUP" build "results/pilot78/$name.part" -o "target/$name.step"
done
~~~
