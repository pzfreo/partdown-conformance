# Six paraboloid tips · Partdown 2

26 December 2026 UTC. [PartUp #160](https://github.com/pzfreo/partup/issues/160)
tracks a spline discrepancy before the Boolean. The [six standalone
sets](all.ids) are in suite/cases under their IDs. Each contains the two
operands and six Boolean programs. The first three IDs selected in
[pilot.ids](pilot.ids) cover the three cutting heights. The other three
[complete the family](remaining.ids). These are separate follow-up results.

## Profile translation

The [source requests](../../../upstream/suite/src/generate/conics.rs#L175-L199)
turn the weight-one quadratic with poles (0,0), (4,0), (8,8) about
the vertical axis. Its meridian is Q(t) = (8t,8t²), 0 ≤ t ≤ 1.
The [published knob and STEP analysis](../../../evidence/discovery/dec26/knob/README.md)
supports a single centripetal cubic for an open segment with four
stations. This is an inference for that form, not a general spline specification.

Choose two interior stations u and v so consecutive parameter increments
are proportional to square roots of chord lengths. For a pair (a,b)
the chord length is 8(b−a)√(1+(a+b)²). Therefore the three values
(b−a)/√(1+(a+b)²) must agree for (0,u), (u,v), (v,1).
The solution used is u = 0.2475105807249709, v = 0.5556726269088509.
To reproduce it, start at thirds, replace the three interval lengths by
the square roots of the respective chords divided by their sum and
accumulate again. The checker verifies the defining equations on the
printed points independently of the iteration.

Both coordinates are polynomials of degree at most two. The global cubic
interpolating them at four distinct parameters must agree everywhere,
since their difference has four roots. There is no approximation by
line segments. The translator restricts this conversion to equal run
and rise in magnitude, with the pole halfway along one axis, weight
exactly one. Rotation by a right angle, reflection, translation or
uniform scaling leaves the normalized parameters unchanged.

## Independent checks

The [minimal extrusion](control.part) has volume 3 ∫₀⁸ (8−x²/8) dx = 128 mm³.
Quiddity measured 126.93147250594147. The clamped STEP meridian starts
at (0,0) with next pole (0.7184349312786494,0.02853044533939562).
This contradicts the horizontal tangent independently of volume integration.
The knot intervals match chord lengths. The public example instead
uses square roots of chord lengths.

The original solid has volume ∫₀⁸ 8πz dz = 256π mm³. Both readers obtain
about 789.487188 mm³ on the same initial STEP in all six cases. All six
fail B0 independently of any later cut. Preserve the additional disagreements
in the comparison files. Do not promote a miss to a measurement fault.
The two 0.01 mm cuts have the same verdict and reason. On the four
smaller cuts the readers disagree on B1 checks. OCCT flags the reverse
difference. Both readers still fail the original volume independently.

## Reproduction

With the [pinned CLI](../../main1ce7/README.md), upstream and OCCT helper,
run these commands from the root in fresh directories. The archived reports
are gzip-compressed. The comparison files preserve both verdicts, reasons,
clause differences and SHA-256 hashes per measured export.

~~~bash
d=pilots/parabolic/tips
node "$d/check.mjs"
cargo build --locked --release --bins
for group in pilot remaining; do
  target/release/partdown-corpus run "$d/$group.ids" "target/tips-$group" \
    --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference
  target/release/partdown-corpus second-opinion "target/tips-$group" "target/tips-$group-occt"
done
~~~
