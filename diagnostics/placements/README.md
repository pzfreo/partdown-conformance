# Parallel spline prisms

[Selection](selection.csv) · [Programs](../../observed/families/placements.py) · [Projected cubic basis](../projected/README.md)

## Rotated copy

The two unions and one difference have profiles that differ by a
rotation of about 0.000001 radians. Recover its sine and cosine from
the determinant and dot product of the first two corresponding radius
vectors divided by the product of their lengths. Check every original
control point, degree, knot and both heights. The control errors must
be below 1e-12 mm. The uniform basis is nonnegative and sums to one,
so the same bound holds on each span. Preserve this rotation even when
the operands also undergo a common change of frame.

For union subtract the same local cutter twice from a larger box at the
two inverse attachment frames. Subtract that remainder from the smaller
enclosing box. Both boxes contain both operands by the triangle inequality
applied to origin, height and maximum control radius. For difference
subtract just the second placement from the first solid.

## Common interval

With parallel equally directed axes and the second base at coordinate
z in the first frame, the intersection can survive only from
L = max(0,z) to H = min(h₁,z+h₂). Extrude A exactly from L to H.
Use B from L−1 to H+1 in its own coordinates after subtracting z.
Intersect by subtracting B's complement within a box enclosing both.
This puts the two horizontal end faces entirely on A and retains
every original wall over the full common interval.

## Periodic rim

Apply the scalar Partdown treatment directly at the original edge
witness. Include the two remaining equal chamfers and the first timed
out fillet by ID on the new binary. The other fillet is eligible only
after three strict results in both modes. Unequal setbacks are excluded.

## Offline check

From the repository root with the public constructor example built,
run the following. This reads only the input geometry and archived
programs.

~~~sh
d=diagnostics/placements
for which in first second; do
  awk -F, '$3=="pilot" {print $1}' "$d/selection.csv" |
    original/target/release/examples/curve_inputs "--$which" >"target/placement-$which"
done
python3 -B "$d/check.py" observed/families/coverage/round102
~~~
