# Rolling contacts on intersecting extrusions

[Selection](selection.csv) · [Construction](../../observed/families/mitres.py) · [Generator](../../upstream/suite/src/generate/splines.rs)

## Upright edges

For two counterclockwise loops A and B, a disk of radius r touching
both walls from within has its centre at an intersection of their
left offsets. At the selected crossing, solve A(u)+r Nₐ(u) =
B(v)+r Nᵦ(v) by Newton iteration. Here N is the unit tangent rotated
90° counterclockwise. Check the radius on both walls. Clip off the
corner through the two contacts, then extrude the disk through the
original height. The added circular segment restores exactly the
material between the chord and the rolling arc.

An [independent check](check.py) reads the actual centre, disk radius
and clipping chord. It constructs the squared distance polynomial on
each of the twenty original uniform cubic spans. Isolating the roots of
its derivative recursively checks each stationary point and both ends.
The minimum on each loop is 1 mm and both contacts lie on the chord.
This also detects an unintended cut by the disk elsewhere on a wall.

## Horizontal edges

For a boss, fillet each complete prism first. The intersection of the
two rounded prisms trims the runs against one another. Their union
with the original block restores the base. For a pocket, make a larger
slab with an independent recess for each loop. Take their union inside
the original stock. At each height this removes the intersection of
the two extended recesses, producing the mitre. Use the actual rim
picks and radius. The original block occupies x = −8 to 18, y = −10 to
10 and z = −8 to 0. Both temporary slabs extend from −30 to 30 in
plan and −10 to 0 vertically. The 80 mm enclosing cube contains them.
