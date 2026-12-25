# Upright chamfers on intersecting spline walls

[Selections](selection.csv) · [Input witnesses and setbacks](witnesses.csv) · [Translator](../../observed/families/chord.py)

The [generator](../../upstream/suite/src/generate/splines.rs) specifies
two periodic cubic walls extruded from z = 0 to 6. The second profile
is the first rotated half a turn about (5,0). Both control polygons
run counterclockwise. The requested distances are straight setbacks
from their crossing, including the case with a separately named wall.
The named witness lies on just one of the two original loops. Assign
the first distance to that wall.

Find the crossing parameter on each loop from the supplied edge pick.
At a crossing, the sign of the cross product of the other curve's
tangent and the current tangent indicates which direction enters
the other solid. Follow the inside branch for an intersection and
the outside branch for a union. Solve for the first point whose
distance from the pick equals the assigned setback. This is a
one-dimensional bisection on each cubic chain.

In every horizontal section the two contacts are the ends of a
straight chord. Extend the chord into a rectangle reaching beyond
the old corner. For an intersection remove the tip with a cut
from z = 7 to −1. For a union fill the recess with an extrusion
from 0 to 6. The first trial cut down from the bottom face and left
the volume unchanged. The through-cut fixes the placement.

The [independent check](check.py) regenerates both control polygons
from the generator's trigonometric formula. It checks the projected
stations and solves for the intersections of each rectangle side with
all original cubic spans. The roots of each signed-distance derivative
partition a span into monotone intervals. Horizontal ray parity against
the opposite loop identifies the exposed boundary. The chord side
must meet it twice, once on each loop, at the prescribed distances.
The other three sides must miss it. Run from the repository root with
`python3 -B diagnostics/chord/check.py observed/families/coverage/round100`.

For the third group the chamfer runs around the raised boss. Its
convex mitre is the common region of two individually bevelled prisms
above the base. Each bevel pick belongs to one original profile.
The two top treatments must build before the intersection. This
approach is separate from the upright setbacks.
