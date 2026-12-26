# Can an open spline describe the paraboloid meridian?

26 December 2026 UTC. Keep the six `paraboloid-tips` IDs in B. The
[public Partdown 2 guide](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/paths.md#interpolating-splines)
(Apache-2.0, accessed 26 December 2026) documents interpolated samples
and a [symmetric arch](../README.md). It does not promise the parameter
spacing needed here. The following observations concern only the
[pinned PartUp CLI](../../main16b8/README.md#reproduce).

[Springcraft](../../../upstream/suite/src/generate/conics.rs#L175)
turns the quadratic with control (4,0) between (0,0) and (8,8).
Its meridian is (8t,8t²). Closing through (0,8) and extruding 1 mm
gives volume ∫₀⁸ (8−x²/8) dx = 128/3 mm³. Turning about the vertical
axis gives ∫₀⁸ 8πz dz = 256π mm³. The later intersection tests the
tiny tip. A wrong stock already disqualifies this translation.

All nine files use an exact point on that parabola up to decimal
rounding. The middle sample is chosen three ways.

* Midpoint uses t = 1/2 for uniform spacing.
* Equal uses t = (√5−1)/2 to equalise the two chords.
* Centripetal uses the unique root of 4t³+2t−1 = 0 in (0,1).
  This sets t/(1−t) equal to the square root of the chord length
  ratio. This hypothesis tests whether the spacing observed in a
  [closed profile](../../../evidence/discovery/dec26/lamp/README.md)
  would work here.

| Sample | Extrusion | Reversed extrusion | Full turn |
|---|---:|---:|---:|
| Exact target, mm³ | 42.666667 | 42.666667 | 804.247719 |
| Midpoint | 43.287001 | 43.287001 | 847.986682 |
| Equal | 42.072234 | 42.072234 | 813.211557 |
| Centripetal | 44.470010 | 44.470010 | 881.470187 |

[Both readers](measured.csv) accepted all nine solids and agreed
within 3e−12 mm³ on the same files. Each export's first
`B_SPLINE_CURVE_WITH_KNOTS` has degree three, a simple interior knot at
the first chord length and a final knot at the sum of both lengths.
For example the forward midpoint knots are 0, √20, √20+√52.

Under this chord rule, any exact nonrational cubic spline tracing
z = x²/8 must have x affine on each span, since squaring a quadratic
or cubic exceeds degree three. Continuous first derivatives at simple
knots then force one common slope. But for adjacent increasing samples
a,b the chord length divided by the x increment is √(1+(a+b)²).
It strictly increases along this half parabola. Thus even more
samples cannot give the exact curve **if** the same rule and simple
knots persist. This argument leaves other syntax and implementations
open. No defect or Springcraft verdict follows from the controls.

## Reproduction

Use the pinned PARTUP, Quiddity 0.7.3 and the repository OCCT 7.8.1
helper. Run at repository root.

~~~bash
set -euo pipefail
cargo build --locked --release --example inspect_export
d=pilots/parabolic/tip
w=$(mktemp -d)
for f in "$d"/*.part; do
    p="$w/$(basename "$f" .part).step"
    "$PARTUP" build "$f" -o "$p"
    grep -m1 B_SPLINE_CURVE_WITH_KNOTS "$p"
done
bash "$d/measure.sh" "$w" > "$w/measured.csv"
cmp "$w/measured.csv" "$d/measured.csv"
~~~

Affected IDs from the [ledger](../../../results/cases.csv)

* paraboloid-tips-2cf6e601fcfb6319
* paraboloid-tips-44786d56e997a44c
* paraboloid-tips-6d89ede239c49d01
* paraboloid-tips-a6f6256a7271680f
* paraboloid-tips-ad3241900c1a1976
* paraboloid-tips-cd97f0c69980c07d
