# Three circular radii on a ten-millimetre cube

The three programs cyclically permute the same dimensions and three
radii (1, 1.5 and 2). This checks construction and placement without
benchmark credit. All files use the [0.2.1 executable](../release021/README.md).
Use the two sibling cutters in this directory. Each [loft](../loft/README.md)
uses circular sections. [Attachments](../attached-cutter/README.md) place
the tool at the original high corner with the axial coordinate measured
from the opposite end of the block. The [reflected control](../loft-reflection/issue.md)
explains why the cutters go from small circles towards large ones.

## Construction

Write R for the largest radius. Use an ordinary fillet on that edge
then clear the R-sized corner cube. On each other edge keep its own
radius r from the far end until depth 2.5R from the corner. Increase
the radius linearly to R between depths 2.5R and 1.5R, then keep it
constant until depth R. Fill the central corner with the octant of
the radius-R ball inscribed against its three faces. All other octants
of that ball lie in the retained block. On each shared plane the
spherical octant meets the quarter cylinder with the same normal.

Use inward coordinates u,v measured from the two adjacent faces.
At each station t the circle of radius t centred at (t,t) touches
both faces. The removed spandrel lies in [0,t]² outside that circle.
Clip the loft cutter to the two centre planes at each height.
The spandrels are disjoint outside the corner cube, since each
occupies only the first R of both transverse directions. Round the
two joins in the loft before clipping. They are away from the
constant test sections. The velocity of a circle on the retained
quarter in the outward normal direction per unit change of radius
is 1 − cos θ − sin θ, zero at the endpoints. Thus at both endpoints
the adjacent spans already meet tangentially and there is no angular
break to round. The far section areas remain (1 − π/4)r² removed
per unit length. Only the interior transition is free. These programs
do not attempt curvature continuity.

## Reproduction

```sh
dir=$(mktemp -d)
for name in unrounded cube xCube yCube; do
    "$PARTUP" build "diagnostics/unequal-rounds/$name.part" -o "$dir/$name.step"
    original/target/release/examples/oval_mass "$dir/$name.step" | tail -1
done
```

| Largest axis | Volume in mm³ | Area in mm² |
| --- | ---: | ---: |
| Z | 981.7925938646362 | 576.0560643861058 |
| X | 981.7925959151781 | 576.0560661011467 |
| Y | 981.7925944528661 | 576.0560648789271 |

These are observed numerical integrals. Independently, before
rounding the loft joins, the removed volume is the corner loss
8(1 − π/6) plus (1 − π/4) times the sum of the three integrals
of the squared section radii. The largest contributes 8×4. Each
other contributes 5r² + 2(r² + 2r + 4)/3 + 4. The small change
from this baseline after blending is not used as an expected value.

The [unrounded control](unrounded.part) gives 981.7925836660321 mm³
against the independent prediction 981.7925836660319 mm³.

## Fixed slope

The [second cube](fixed.part) extends each transition symmetrically
about depth 2R for a length 2(R − r). This keeps dr/dz at 1/2 in
both lofts. The two limiting sections are each r away from the
ends of the interval [R,3R]. Use a blend radius of min(r,2(R−r))/4,
at most a quarter of either clearance or transition length.
The 0.2.1 reader measured 981.7836595072916 mm³ and
576.0709487066863 mm². This changes the free interior geometry.
The three radii and the spherical corner stay the same.
