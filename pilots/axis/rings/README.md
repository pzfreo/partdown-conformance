# Periodic splines about an axis, 26 December 2026 UTC

Five requests admit a precise conversion **if** a closed plotted
spline uses the periodic interpolation observed in the
[MIT lamp pair](../../../evidence/discovery/dec26/lamp/README.md).
That register records both links, date, licence, commit and measured
controls. The public example wraps the plot spline in a formula for
loft sections. Direct use in a sketch for extrusion or revolution
remains unconfirmed. [PartUp #137](https://github.com/pzfreo/partup/issues/137)
covers the public pair. These nine original controls are local only.

## Screening the requests

The [read-only screen](audit.mjs) checks all 152 first gaps. Of 141
uniform periodic cubic requests, five use the [regular octagon
generator](../../../upstream/suite/src/generate/conics.rs#L419-L429).
The [results](screen.json) give each ID and input record. Every other
cubic has longest to shortest station chord ratio at least 1.0739.
The 11 noncubics need separate evidence. The screen makes no claim
that unequal chords preclude every alternative parameterisation.

At a uniform cubic knot the station is (A+4B+C)/6 for consecutive
controls A,B,C. For a regular octagon of circumradius R, the relative
vectors for A and C sum to √2 times the vector for B. So the stations
are another regular octagon of radius r = R(4+√2)/6 about the same
centre. All chords are equal and centripetal intervals are uniform.
Periodic cubic interpolation recovers the original curve uniquely
because the cyclic control matrix with diagonal 4 and neighbours 1
is strictly diagonally dominant. No polygonal approximation is required.

The leftmost station has x = centre x − r. This is the minimum
because each span lies in the convex hull of its cubic Bézier poles.
Each internal pole is a positive blend of two adjacent controls with
weights 1/3 and 2/3. The smallest possible x of such a pole is also
centre x − R(2+cos(π/4))/3. Thus the two crossing cases reach negative
x. The three tangent-to-axis family members actually have positive
clearance of about 0.1441 mm, despite their control polygons crossing.

## Independent controls

* section-1 through section-3 extrude by 1 mm for R = 1, 2, 2.5.
* clear-1 through clear-3 turn R = 2.5 at x = 2.4 by one, two and
  three quarters of a revolution.
* cross-1 through cross-3 request full turns at x = 1 for R = 1.5,
  2, 2.5. The axis cuts the interior in each. A parser error cannot
  demonstrate the specific geometric refusal required by Springcraft.

For consecutive controls A,B,C,D the cubic coefficients in ascending
powers are (A+4B+C, 3(C−A), 3(A−2B+C), −A+3B−3C+D)/6. Integrating
(x y′−y x′)/2 over [0,1] and summing all eight spans gives section
area 2.55498075746545 R². The clear turn volume is that area times
2.4 times the absolute angle in radians by centroid symmetry.

[PartUp 0.2.6 at 16b827ee](../../main16b8/README.md#reproduce)
[rejected all nine](diagnostics.txt) at the opening parenthesis of
plot. No STEP was produced. No reader or judge was invoked. Keep the
five in B pending evidence on closed sketch interpretation and a
working formula or direct form. The [plot reference](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/paths.md)
(Apache-2.0, accessed 26 December 2026 UTC) confirms endpoint inclusion.

## Reproduce at repository root

~~~bash
set -euo pipefail
d=pilots/axis/rings
node "$d/audit.mjs" | cmp - "$d/screen.json"
w=$(mktemp -d)
for f in "$d"/*.part; do
    p="$w/$(basename "$f" .part).step"
    if "$PARTUP" build "$f" -o "$p" >>"$w/log" 2>&1; then exit 1; fi
    test ! -e "$p"
done
cmp "$w/log" "$d/diagnostics.txt"
~~~
