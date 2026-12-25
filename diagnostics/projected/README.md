# Cubic prism walls from oblique lofts

This construction uses the [four-point interpolation hypothesis](../cubic-spans/README.md),
[lofted sections](../loft/README.md) and the
[inverse attachment of imported cutters](../attached-cutter/README.md).
The [program generator](../../observed/families/projected.py) emits standard
Partdown 2. Chord-length interpolation is a black-box property checked
on the tested release. It is not a general language guarantee.

## Change the sketch plane

Let P(t) = p + At + Bt² + Ct³ on a unit knot interval.
The secant velocity between u and v is

    V(u,v) = A + B(u+v) + C(u²+uv+v²).

At four ordered parameters the three secant speeds must be equal
in the sketch plane. Choose a positive definite symmetric matrix M.
For each velocity (x,y) the squared speed in this metric is
(x²,2xy,y²) dotted with (M₁₁,M₁₂,M₂₂). Take the cross product of
two successive row differences and choose the sign of positive trace.
Discard nonpositive determinants. Among the interior samples j/19, k/19
choose the smallest ratio of principal stretches.

Normalize the smaller eigenvalue to one. With the larger eigenvalue
1/c² the sketch coordinates are stretched by 1/c along its eigenvector.
Place the sketch at inclination arccos(c). Orthogonal projection undoes
the stretch. Let s = √(1−c²). The local X and Z basis vectors are
(c,0,s) and (−s,0,c) in principal coordinates. Translate the upper
profile by (sH,0,cH) in this local basis. Every loft generator then
has world displacement (0,0,H). Because the tilted samples have equal
secant speed, their chord-length parameters recover the original
polynomial parameter up to affine rescaling. The four samples identify
the exact projected cubic.

## Why one fixed span can still fail

For four ordered parameters a,b,c,d, write U,V,W for their successive
secant velocities. Then

    det(U,V) = (c−a) F(a,b,c)
    F(a,b,c) = det(A,B) + (a+b+c) det(A,C) + (ab+ac+bc) det(B,C)
    det(V−U,W−U) = (c−a)(d−b)(d−a) det(B,C).

The three quadratic Bézier derivative controls project positively on
the span chord for the certified rows. Thus the velocities lie in a
common open half-plane. Any invertible linear stretch preserves that
property. If F has strict sign opposite to det(B,C), the three
velocities turn in that opposite order about the origin. Equal-length
points in one open semicircle have the same triangle orientation as
their angular order. The last identity contradicts this, even after
a stretch. F is affine in each variable separately. Checking the
eight cube vertices reduces to four values indexed by the number
of ones. [Exact rational checks](metrics.py) certify this obstruction
on at least one span of 121 of the 136 [first operands](first.csv).
The [second operand check](second.csv) covers the 60 spline-prism
pairs. A grid miss alone is inconclusive.

## Continue and trim

The sign argument only applies when all four samples stay inside the
original interval. For the other construction continue the same
polynomial to t > 1, trying both traversal directions. Accept only
extensions whose four Bézier controls relative to the common centre
have strictly ordered polar angles in an open half-plane. In fact
all earlier–later determinants must have the traversal sign.
The derivative of the polar angle has that same sign throughout.
To see this, expand det(P,P′) using Bernstein weights. For i < j,
the coefficient of det(Pᵢ,Pⱼ) is the product of their weights times
(j−i)/(t(1−t)) on the normalized open interval. Thus the extension
never doubles back. A plane through the original end ray and the
vertical generator trims exactly the extra interval. The continuation
search minimizes squared interval length times stretch among the
tested options, preserving successful unextended spans.

Close the outside of each strip along its two end rays and a far
chord. Its distance from the centre is the far radius times the
cosine of the half-angle. This clears both the control hull and
the rectangular blank. Bound vertical drift with the projected
control hull and place both caps beyond the stock. Original end rays
wind once around the centre, so the set of cuts removes precisely
the region outside the spline. For two solids A and B, intersection
is A minus (C minus B) for an enclosing box C. Union is C minus
(C′ minus A minus B), with a strictly larger box C′. Differences
use the second prism directly as a cutter.

## Original controls on PartUp 0.2.3

[Panel](panel.part) imports [a tilted strip](shiftSpline.part).
Its through-points at 0, 1/3, 2/3 and 1 are (0,0), (3,4), (8,4),
(11,0). Integrating the height above −2 against dx gives 60.4 mm².
The projected area is 0.8 times this, so the panel volume is
720 − 3 × 0.8 × 60.4 = 575.04 mm³. The reader returned 575.0400000000002.

The two original octagons have radial controls at multiples of π/4
listed in [check.py](check.py). Integrate each span by summing
xᵢ j yⱼ/(i+j) over monomial indices i ≥ 0, j > 0, then multiply
by height 3. The standalone checker reconstructs both tilted sections
and the optional cut plane before interpolating and comparing
four distinct coordinates on each actual span.

| Control | Integral (mm³) | STEP volume (mm³) |
|---|---:|---:|
| [Direct projection](demo.part) | 127.27375579251846 | 127.27375579251861 |
| [Continuation and trim](continued/demo.part) | 128.27901843299603 | 128.27901843299583 |

~~~sh
d=diagnostics/projected
python3 -B "$d/check.py"
cargo build --locked --release --manifest-path original/Cargo.toml --features observed --example curve_inputs --example oval_mass
for which in first second; do
  tail -n +2 "$d/$which.csv" | cut -d, -f1 | sort -u |
    original/target/release/examples/curve_inputs "--$which" |
    python3 -B "$d/metrics.py" | diff - "$d/$which.csv"
done
work=$(mktemp -d)
for input in panel demo continued/demo; do
  "$PARTUP" build "$d/$input.part" -o "$work/out-${input%/*}-${input##*/}.step"
done
original/target/release/examples/oval_mass "$work"/*.step
~~~

## Paired inventory

[The paired screen](screen.csv) uses only the two constructor profiles,
without consulting STEP outputs or running Springcraft. Both first and
second profiles admit unextended samples for nine pairs. Group these
by the first profile's span count (8, 10 or 12). For the other 51,
count the extended spans over both operands. The groups have 1–2,
3–4 and 5–8 continuations. Order each group by total span count,
maximum stretch rounded to five places, then ID. Use the first, upper
median and last as pilots. The other rows require a qualifying triple
before execution. No candidate receives credit from this screen.

~~~sh
d=diagnostics/projected
work=$(mktemp -d)
for which in first second; do
  tail -n +2 "$d/second.csv" | cut -d, -f1 |
    original/target/release/examples/curve_inputs "--$which" >"$work/$which"
done
python3 -B "$d/screen.py" "$work/first" "$work/second" | diff - "$d/screen.csv"
~~~

## Following a projected cut with an edge operation

The [feature inventory](edits.csv) covers 47 additional inputs with a
straight spline wall. It reads only the requested operations and point
counts, including the single-action chains. Sixteen require two chamfer
distances. Projecting the stock alone does not solve unequal distances.

~~~sh
d=diagnostics/projected
tail -n +2 "$d/edits.csv" | cut -d, -f1 |
  cargo run --locked --release --manifest-path original/Cargo.toml --features observed --example curve_features |
  python3 -B "$d/edits.py" | diff - "$d/edits.csv"
~~~

The [direct fillet control](fillet.part) adds a 0.25 mm tangent
fillet to the upper perimeter of the first octagon. In a normal
section the rounded corner removes area r²(1−π/4) with inward
first moment r³(5/6−π/4). Integrate the Jacobian 1−κu around
the simple contour, whose total signed turning is 2π. The perimeter
is 23.09503311569 mm by integration of the polynomial speed.
Expected volume is 127.27375579252 − 23.09503311569 r²(1−π/4)
+ 2π r³(5/6−π/4) = 126.96869703413 mm³. The measured 0.2.3
volume was 126.96869703406 mm³, both with one witness and when
selecting all eight edges. The [paired chamfer](rim/README.md)
has a separate refusal.
