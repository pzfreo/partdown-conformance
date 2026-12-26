# Separated spline walls in Partdown 2

26 December 2026 UTC. [PartUp #167](https://github.com/pzfreo/partup/issues/167)
and [point variant](https://github.com/pzfreo/partup/issues/167#issuecomment-8101521501)
use the [57c7ebded CLI](../README.md#reproduction). These two diagnostic
programs isolate a failure. They do not replace any Springcraft input.
No benchmark mark changes.

## Independent examples

Start from the published [four-station cubic interpretation](../../../evidence/discovery/dec26/knob/README.md).
The two placed prisms in each example use a single curved side and
two straight sides. They retain the frames of eb121c82721ce1d2 and
884a90f5803191df respectively. Each uses new closing vertices and
subtraction. The first diagnostic uses four-decimal sketch stations.
In both, the result must be the unchanged first operand.

| Program | Minimum clearance bound | Expected volume (mm³) | PartUp numerical failure |
|---|---:|---:|---|
| [wedges.part](wedges.part) | 1.117 mm | 17.555596637450634 | Intersection curve did not reach tolerance |
| [point.part](point.part) | 0.373 mm | 4.979385537375531 | Intersection point did not converge |

Project on the normalized cross product of the two extrusion directions.
Each prism has the same range as its profile along this direction.
[The independent calculation](check.mjs) interpolates the four points
with centripetal spacing, converts the cubic to Bernstein form and
bounds the entire profile by the four controls and the closing vertex.
It checks convex ordering, then integrates (x dy − y dx)/2 around the
profile and multiplies by height. Quiddity 0.7.3 measured the isolated
wedges.part operands as 17.55559663745051 and 6.182050161362976 mm³
and reported both geometrically valid.

## Scope within the seven prism misses

[The input audit](spans.mjs) uses the reported side index minus two as
the cubic span, checking the diagnostic location against its projected
range. For uniform cubic controls A,B,C,D the span's Bézier controls are
(A+4B+C)/6, (2B+C)/3, (B+2C)/3 and (B+4C+D)/6.
The paired wall bounds are disjoint for 4906a32766e17b8e (union,
0.746 mm or more), 884a90f5803191df (moved intersection, 0.689 mm)
and eb121c82721ce1d2 (moved intersection, 2.035 mm).
This concerns only the indicated pair of walls. Other faces of the
original solids can intersect. An index and approximate location
alone do not prove an identical internal cause.

The ranges overlap for a580ac270c1073a3, d990bfc36091e95a and
e67cf3971d9561b8. [Crossing walls](../crossed/README.md) isolates all three under PartUp #174. See the [rotated cut](../turned/README.md) for invalid result
5047af56fefb81d4. No measurement override applies.

~~~bash
cd pilots/fix160/separated
node check.mjs
node check.mjs --point
node spans.mjs
"$PARTUP" build wedges.part -o wedges.step
"$PARTUP" build point.part -o point.step
~~~
