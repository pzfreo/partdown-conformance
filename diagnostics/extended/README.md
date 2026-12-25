# Recovering an exact cubic inside a longer spline

The [public point-list form](../closed-spline/issue.md) can carry
more than four samples. [Chord-length constraints](../cubic-spans/README.md)
rule out the simple four-point construction on many spans. Here three
extra samples beyond **each** end impose the endpoint derivatives of
one central interval. Radial cuts discard the six auxiliary intervals.
The interpolation convention is a hypothesis tested on the supplied
[PartUp 0.2.4](../release024/README.md). Other implementations may
choose another interpolation convention.

## Independent control

The retained meridian has x = 5 + 5t and z = 1 + 3t − 4t² + t³
for 0 ≤ t ≤ 1. The floor is z = −5. Integrating 2πx(z+5) dx gives
1510.5824676010923 mm³. The original mass reader returned
1510.5824676010925. The four active cubic controls in the published
test program's PartUp export agree with the polynomial's polar form
within 3.5 × 10⁻¹⁴ mm.

```sh
"$PARTUP" build diagnostics/extended/control.part -o target/extended-control.step
python3 -B diagnostics/extended/control.py target/extended-control.step
original/target/release/examples/oval_mass target/extended-control.step
```

## Solving for the extra samples

Normalize the central chord length to one. Call its unit direction v
and its desired initial and final derivatives d and e in that parameter.
Let u₀, u₁, u₂ be the three incoming chord directions in traversal order,
with lengths h/H, h/H and h. For knots with adjacent lengths a,b and
chord directions u,w, continuity of the second derivative gives

    b Dᵢ₋₁ + 2(a+b) Dᵢ + a Dᵢ₊₁ = 3(bu + aw).

Set the initial derivative to the derivative of the unique polynomial
through the first four samples at chord-length knots. Eliminating D₀,
D₁ and D₂, with D₃=d and D₄=e, gives

    A = 8 + 7H
    α = H (3/2 − 1/(H+2))
    β = H (17/2 − 1/(H+2) − 2/((H+1)(H+2)))
    γ = 3A − 12 − 2H/((H+1)(H+2))
    αu₀ − βu₁ + γu₂ = (2A(1+h) − 4)d + Ah e − 3Ah v.

Choose u₀ and solve for the other two unit vectors by intersecting
circles. Repeat at the other end in reverse. The implementation uses
h = 0.04 and H in {6,2,20}. It bisects when it cannot certify a narrow
angular sector. This changes the partition while preserving each
polynomial. [The checker](check.py) independently solves all eight
derivatives by elimination and tests four distinct parameters on
every retained interval against the original uniform spline basis.
Four matching values identify a cubic uniquely. It also checks the
angular order of every Bézier control hull and the trimming rays.

## The shared ten-span curve

[Selected inputs](selection.csv) use a common curve at different scales.
Both stocks use 27 sectors. Outside chords clear the blank. The two
clipping planes of each sector run through its original endpoints.
Strictly ordered radial control directions keep discarded spans outside
the sector. For the loft, the extension scales at heights −1 and 11
are 1.04 and 0.56, giving 1 and 0.6 on the original caps.

The meridian integral π∮x² dz predicts 1265.206820287859 mm³ for
the complete turned ring. The loft volume is base area times
10(1+0.6+0.6²)/3, or 2014.4782111550974 mm³. PartUp exports measured
1265.2068202878547 and 2014.4782111644831 respectively. These are
independent stock checks. Only original judge results count.

## Convex contact alternative

The direct fillet attempt encounters the next face across a cubic join.
For the lower part of the ring, let P(t) be the meridian in radius and
height, N its inward unit normal, r the requested radius and h the cap
height. Solve (P+rN)ᵧ = h−r on the selected side. The solution gives
the centre C = P+rN and the upper contact (Cₓ,h). The two radius
vectors sum in the direction of the arc midpoint. An unselected rim
ends at Pᵧ=h. Retain only the spline intervals between the contacts
and remove the upper region with one revolved profile.

The checker independently recovers both parameters by height, checks
the tangent dot product and radius, and verifies the intervening cubic
segments. From the repository root with the original examples built,
pass the recorded cases directory as the first argument below.

```sh
cut -d, -f1 diagnostics/extended/selection.csv | tail -n +2 >target/extended-ids
original/target/release/examples/curve_features <target/extended-ids >target/extended-features
original/target/release/examples/curve_inputs --first <target/extended-ids |
  python3 -B diagnostics/extended/check.py "$cases" target/extended-features
```

## Raised rings and chamfers

For a raised ring retain the complementary intervals from the seam to
the left contact and from the right contact back to the seam. Reverse
the signed radius in the centre equation and remove material below
the contact path. Extrude the original 32 by 32 plate from h−3 to h.
This puts the blend in the concave corner at the foot of the ring.

For a bevel, measure the curved setback as a straight chord in the
meridian, starting at the original rim. Solve for the nearest contact
on the retained side. Measure the other setback along the plane and
connect the contacts by a segment. The second witness of an ordered
pair identifies the face for the first setback. For these cases use
[feet.csv](feet.csv) in place of selection.csv in the check above.

The [direct rolling operation](direct/outcomes.csv) was refused for
all three lower fillets in both modes on 0.2.4. The same three passed
at 1e-7 with the contact construction in both modes. These are two
representations of three IDs. [PartUp #87](https://github.com/pzfreo/partup/issues/87)
has an [independent sleeve and controls](closed-rim/issue.md) showing
the limitation at a smooth subdivision. The tapered loft fillets also
failed but with a different diagnostic. Simple loft controls succeeded,
so there is no independent attribution for those cases yet.

## Splitting a parabolic wall

[PartUp #88](https://github.com/pzfreo/partup/issues/88) isolates the
effect of a join on a tapered wall. [Original examples and reproduction
instructions](parabolic/issue.md) include the two stocks. The joined
stock refuses both top edits. A single symmetric parabolic cutter
permits both. The same volume integral applies to the two stocks.
Run `python3 -B diagnostics/extended/check_parabola.py` to check the
four stations on each of the two retained spans at both section heights.
The maximum residual was below 1.61 × 10⁻¹⁴ mm. This isolates a compiler
limitation but does not establish the cause of every tapered refusal.

## Standalone results on 0.2.4

| Tests | Strict live | Strict replay | Additional IDs |
|---|---:|---:|---:|
| [Lower fillets](../../observed/families/coverage/round104/outcomes.csv) | 3/3 | 3/3 | 3 |
| [Raised fillets](../../observed/families/coverage/round105/outcomes.csv) | 3/3 | 3/3 | 3 |
| [Equal and ordered chamfer pilots](../../observed/families/coverage/round105/outcomes.csv) | 6/6 | 6/6 | 6 |
| [Remaining two chamfers](../../observed/families/coverage/extend105/outcomes.csv) | 2/2 | 2/2 | 2 |
| [Tapered cap pilots](../../observed/families/coverage/round104/outcomes.csv) | 0/6 | 0/6 | 0 |

These are all fourteen turned rim IDs. The six tapered refusals
include a retry of 041312f1c5f7773e from round 90. The other five
tapered cap IDs were not expanded.

To check all twenty records from the repository root with the
original examples built, run the following.

~~~sh
for batch in round104 round105 extend105; do
  cases="observed/families/coverage/$batch/cases"
  ls -1 "$cases" >target/extended-ids
  original/target/release/examples/curve_features <target/extended-ids >target/extended-features
  original/target/release/examples/curve_inputs --first <target/extended-ids |
    python3 -B diagnostics/extended/check.py "$cases" target/extended-features
done
~~~
