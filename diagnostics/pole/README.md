# Paraboloid with its pole at the first knot

[Original input](../../upstream/suite/src/generate/conics.rs#L175-L228) · [Selection](selection.csv) · [Complete control](complete.part)

The [spline window](../spline-window/issue.md) is still refused on
PartUp 0.2.4. A spline starting exactly at the axis provides another
way to revolve z = x²/8 for x from 0 to 8. The construction uses
[point-list evidence and the interpolation hypothesis](../extended/README.md).

## First interval

Normalize the first chord to length one. Write P(t) = (at, bt²) for
0 ≤ t ≤ 1 with (a,b) = (2,0.5)/hypot(2,0.5). The derivative at zero
comes from the cubic interpolating the first four samples. Every
polynomial Q(t) = P(t) + c t²(t−1), with c a two-vector, has the
right initial derivative and the first two values. Choose further
knot distances l and m. Put j = 1+l and k = j+m.

The next two chord directions u and v must be unit vectors. Substitution
gives u = (a,b(1+j)) + j²c and v = (a,b(k+j)) + λj²c with
λ = (k²(k−1)−j²(j−1))/(mj²). Eliminate c and intersect two circles
to solve for u and v. The stored solution uses l = 0.6845086998342872
and m = 0.6903775433224432. Start with the desired derivatives at
0 and 1, propagate through the next two intervals by second derivative
continuity and apply the three-sample extension on the right as in
[the interior construction](../extended/README.md). Keep the first
interval and discard everything above z = 0.5.

## Completing the turn

Keep the middle intervals on radii [2,5] and [5,8]. Their height
limits are 0.5, 3.125 and 8 mm. Subtract exterior material out to
radius 12 from a cylinder of radius 8 beginning at z = −0.5.
The first cutter reaches down to −1 so it removes the whole lower
extension without two faces meeting at an isolated point. The
[checker](check.py) solves the full interpolation systems from the
standalone samples. It bounds discarded spans by their Bézier hulls
and tests four stations on each active interval. These determine
the polynomial. Maximum residual was below 3.41 × 10⁻¹⁴ mm.

A section at z has area 8πz. Integral volume to height h is 4πh².
The full control measured 804.2477193189902 mm³ against 256π.
For the test cases, map the cutters into the original frame. The
18 by 18 box covers the entire cross-section. Its bottom is below
the pole, so the intersection and forward difference are horizontal
cuts. The reverse difference removes the full turned part from the
box. Keep the union as an addition of the specified box.

~~~sh
python3 -B diagnostics/pole/check.py
"$PARTUP" build diagnostics/pole/complete.part -o target/pole-full.step
original/target/release/examples/oval_mass target/pole-full.step | tail -1
~~~

## Prism controls

For each paired extrusion move the base to the far cap, negate the
frame y and z axes and negate the second sketch coordinate. Reverse
the control list to preserve winding. For a uniform knot vector this
reverses the spline parameter. World points are unchanged at
complementary heights. Swap operand order for union and intersection,
keeping difference directed. This tests sensitivity to the orientation
of the trimming tools without changing the original solids.

To verify the original operands against the recorded placements, build
the original curve_inputs example and run the following with the
recorded round directory in `batch`. The pole checker maps four
azimuths at every joint back into the cutter. The prism checker recovers
the cap frame from the program and evaluates the actual oblique cutters
at the cubic stations.

~~~sh
for w in first second; do
  ls -1 "$batch/cases" | original/target/release/examples/curve_inputs "--$w" >"target/pole-$w"
done
python3 -B diagnostics/pole/placements.py "$batch"
~~~
