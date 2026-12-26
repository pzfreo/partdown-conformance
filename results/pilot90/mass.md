# Missing mass on spheroids and cap finishes

> Historical diagnosis. See the [boundary measurement retests](../../pilots/residual/README.md) for the later passes.

**Retest** — [All 13 mass-only cases](../../pilots/pole-mass/README.md) passed after integrating missing face measurements and inertia on the exported STEP. [Nine more passed](../../pilots/pole-points/README.md) after checking section radii and companion-band inertia. Two thin caps remain under review. The original evidence below is preserved.

## Original assessment

The [call table](mass.csv) covers **68 explicit mass failures in
24 IDs** from the [nine pilots](record.json) and [expansion](../round90/record.json).
On 26 December 2026 UTC the read-only probe rechecked each saved
STEP against its SHA-256 and reproduced a missing Quiddity 0.7.3
solid mass in every call. A blank value in an export log alone does
not establish a failed request. The table requires both the volume
and area errors in a named Springcraft operation. It excludes later
checks such as seam rotations outside the operation list.

| Evidence per case | IDs | Interpretation |
|---|---:|---|
| mass only | 13 | Measuring fault. All failed checks have missing mass, a NaN value or bound, or a B7 comparison against a missing operand volume. OCCT passed the original checks and both scalar calculations support its measurements. |
| point failure | 9 | Four B9 cases and five B15 or B43 cases have additional point failures. A mass calculation cannot settle those. |
| secondary miss | 2 | The [thin caps](README.md#expansion-reader-comparison) also trouble OCCT. Keep the two marks separate. |

[B7](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L5026-L5030)
requires exact equality with the earlier volumes. NaN fails even a
comparison with itself. None of the 13 measuring faults counts as
a pass. A successful primary replay is still required. No PartUp
defect follows from these missing values.

OCCT returned both scalars for 67 calls on the same files. Maximum
absolute differences from the independent calculations were
9.93 × 10⁻¹⁰ mm³ and 1.12 × 10⁻⁹ mm², both for the oblate chamfer
at call 0002. These are observations, without any new acceptance
threshold. For spheroids-2046dd0e32e52398 call 0010 neither reader
returned mass for the moved intersection. Its predicted volume is
about 1.69646 × 10⁻¹⁰ mm³.

## Where the face measurements stop

The [face trace](face-mass.csv) covers all 274 paired export entries
for these 24 cases, including calls with successful measurements and
calls outside the named operations. The [probe](../../examples/missing_mass.rs)
checks every digest and reads each of the 166 distinct files once.
The first ID and call identify a representative of each hash. Join by
hash to recover repeated calls from the original comparisons.

Of 526 face measurements, 94 were unavailable on 90 distinct exports.
Every missing value came from a surface of revolution. All 272 other
faces returned values. Neither the integration budget nor the reader's
net refusal diagnostic flagged any face. Every missing measurement
coincided with unavailable shell mass before the solid refusal check.

| Position of axial endpoint in the STEP meridian | Mass available | Mass unavailable |
|---|---:|---:|
| First | 102 | 0 |
| Last | 58 | 94 |

For this diagnostic, endpoint distance to the rotation axis is the norm
of the cross product of the displacement from the axis origin and the
unit direction. A distance below 10⁻¹⁰ mm labels a pole. This grouping
does not change any judge test. The 58 successful last-endpoint examples
rule out endpoint order alone as an explanation. For example, the
chamfer case ending in 1414e1e5c71fdae3 returns mass for face #70 on
call 0003 but loses it for #1101 on call 0002. Both have a last-endpoint
pole and a repeated edge.

Among the original 68 named failures, 64 calls lack one face measurement
and four lack two. No missing value has been replaced by an OCCT result.
Reproduce using the two archived primary run directories.

~~~sh
cargo run --release --locked --example missing_mass -- "$P90" "$R90" >target/face-mass.csv
cmp results/pilot90/face-mass.csv target/face-mass.csv
~~~

## Independent calculations

The [probe](../../examples/spheroid_mass.rs) takes only dimensions,
relative placements and operation parameters from the input. It
does not read expected measurements or construct geometry. For
[semiaxes a and c](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/conics.rs#L36-L166)
write u = z/c. Integrating discs of radius a√(1 − u²) from c − h
to c gives πa²h²(1 − h/(3c))/c. Integrate the surface element
2πa√(1 + ((a/c)² − 1)u²) dz over the same heights. A whole
spheroid has h = 2c. Add the disc to close an intersection cap.
For a box with the cap removed, subtract that disc from the box
area and add the exposed curved surface. The box dimensions along
its common axes determine the cut height. Equal spheroids with
centre distance two after scaling the axes to unit radius touch
only at a point. Their volumes and areas add in a union. Coincident
spheroids contribute one copy.

For a [finished rim](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L560-L636)
the base is at c/2. Solve for the contact height by bisection.
For equal chamfer distances d the chord to the rim is d. Add the
frustum between that contact and the inset base. For a fillet the
contact minus d times the outward unit normal has height c/2 + d.
If its radius is R, the rounded strip has radial coordinate
R + d cos θ, from −π/2 to the normal angle. Integrate πr² dz for
volume and 2πr d dθ for area, including the closing disc separately.
The numerical integrals use composite Simpson sums with 4,096 and
8,192 intervals as a convergence check. Rigid moves preserve both
scalars.

## Replay

Regenerate the call table offline. The optional second command also
reads the original archived exports from the two session directories.
Run from the repository root. Set P90 and R90 to the two run roots.
A new build with different STEP bytes must be audited separately.

~~~sh
cargo run --locked --release --example spheroid_mass >target/mass.csv
cmp results/pilot90/mass.csv target/mass.csv
target/release/examples/spheroid_mass "$P90"/session-1/* "$R90"/session-1/* >target/rechecked.csv
cmp results/pilot90/mass.csv target/rechecked.csv
~~~

## Point classification on the same exports

The [point records](points.json) cover the nine additional point
failures above. The [probe](../../examples/classification_probe.rs)
queries both readers without invoking PartUp. It uses the
[global B15](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L1765-L1788)
and [B43](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L1362-L1377)
points from the combined bounds of stock and finished cap. For B9
it uses the overlap of the two operand bounds. Each set has 4,096
points. These are individual comparisons before any judge excusals.
An unknown classification counts as a discrepancy here even when
it caused a whole judge batch to return no answer.

Across 17 exports there were 69,632 individual comparisons per reader,
including repeated coordinates after seam rotations. OCCT 7.8.1 agreed
on all of them. Quiddity 0.7.3 disagreed on 24,284 including 68 unknowns.
Each of the 13 cap exports had 1,769 discrepancies. The four intersection
exports had 187, 206, 297 and 597 respectively in ID order. In each
export the first disagreement was an interior point reported outside
by Quiddity. These are measuring faults on those points. They confer
no new judge passes.

| Call | Check | Export |
|---|---|---|
| 0002 | B15 | Original cap finish |
| 0004 | B9 | Spheroid intersected with box |
| 0008 | B43 | Finish after rotating the seam by the golden angle |
| 0010 | B43 | Finish after bringing the seam beside the selected point |

The [regression](../../tests/results.rs) checks the first disputed
point in each export independently. In the spheroid's frame its
squared normalized distance is (x² + y²)/a² + z²/c². For the
intersection the same point must be between the box limits on all
three axes. On the caps the disputed height is above the base plus
twice the fillet radius or above the base plus the chamfer distance.
Neither finish changes the surface that high. For example, the
oblate chamfer point (0.853279, −0.526279, 1.636068) is above
1 + 0.3 mm and has squared normalized distance below one.

These samples do not cover the separate near-blend batch or the
two tiny caps. Preserve the original classifications. Replay with
the two archive variables above and the same OCCT helper used for
the original second opinion.

~~~sh
export P90 R90
bash results/pilot90/points.sh
~~~

## Thin-cap trace

The [four traces](thin-caps.json) isolate why a secondary miss is
not necessarily the same failure as the primary one. Both cases
intersect a prolate spheroid with a box starting 0.000006 mm below
the pole. The stationary intersection is call 0004 and the moved
intersection is call 0010. The [read-only diagnostic](../../examples/thin_caps.rs)
uses the original CLI inputs and the exact exports identified in
the [reader comparison](../round90/comparison.json). It checks the
STEP meridian control points and rational weight, axis, cutting
plane and circular rim. These checks are specific to the four hashed
files and do not certify all STEP topology.

The upper meridian goes from (3,0) to (0,6) with tangent intersection
(3,6) and weight 1/√2. Its normalized coordinates satisfy the unit
circle equation. At depth h below the pole the squared radius is
9(h/6)(2 − h/6). At h = 0.000006 mm the disc area is about
5.654864 × 10⁻⁵ mm² and the curved face has strictly greater area
since its orthogonal projection covers that disc. The axial midpoint
has clearance 0.000003 mm from the base and pole, 30 times the
classification tolerance. No off-axis point of the curved face is
closer. At depth t the squared distance from the midpoint is
9(t/6)(2 − t/6) + (t − h/2)², increasing on [0,h].

| ID suffix | Call | Quiddity curved area | OCCT curved area | Quiddity midpoint | OCCT midpoint |
|---|---|---:|---:|---|---|
| 2046dd0e32e52398 | 0004 | 5.654875 × 10⁻⁵ | 0 | In | On |
| 2046dd0e32e52398 | 0010 | unavailable | 0 | Out | On |
| a02fa00c033cfef6 | 0004 | 5.654875 × 10⁻⁵ | 5.654875 × 10⁻⁵ | In | Out |
| a02fa00c033cfef6 | 0010 | unavailable | 5.654875 × 10⁻⁵ | Out | Out |

Quiddity recognized one valid, geometrically valid solid in all
four exports. It lost the curved face mass after movement in both
cases. OCCT retained both faces of the first case but returned zero
area for the surface of revolution and signed volumes of −2.07 × 10⁻²⁰
and −2.81 × 10⁻²⁰ mm³. The normal mass query correctly rejects
these nonpositive results. The second case has positive mass in
OCCT even though the original B9 midpoint was classified outside.
The trace reproduces that exact marked coordinate. The moved
midpoints are additional diagnostics. These reader faults establish
neither a compiler failure nor a judge pass.

The optional OCCT query `mass_trace` returns raw diagnostic numbers
only. It is never called by the scoring worker. From the repository
root with R90 pointing to the original expansion run, replay with

~~~sh
bash build-occt.sh
cargo run --release --locked --example thin_caps -- "$R90"/session-1/* >target/thin-caps.json
cmp results/pilot90/thin-caps.json target/thin-caps.json
cargo test --release --locked --test results thin_caps_retain_signed_reader_diagnostics_and_original_marks
~~~

## Near-blend follow-up

Only the three oblate cap pilots missed the separate near-blend B15
check. The prolate finishes with B43 failures passed this batch.
The [individual classifications](near.json) reproduce the
[Springcraft coordinates](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L1657-L1681)
on archived call 0005, byte-identical to calls 0002 and 0006.
Each batch contained 4,096 queries. Unknowns are included in the
discrepancy counts. The original judge returned an ambiguous point
for each batch. Individual counts below are diagnostic only.

| ID suffix | Quiddity discrepancies | Unknowns | OCCT discrepancies |
|---|---:|---:|---:|
| 1414e1e5c71fdae3 | 2,261 | 167 | 0 |
| 18d455c7feda70ad | 2,912 | 69 | 0 |
| f7f68756a67ebd20 | 2,923 | 79 | 0 |

Each first disputed point is between the base and the upper
contact of the finish. Compare its cylindrical radius to the
linear interpolation between the chamfer endpoints, or to
R + √(d² − (z − z₀)²) on a fillet centred at (R,z₀).
The chamfer point is outside and both fillet points are inside.
Quiddity reversed each result. The regression checks the three
section calculations independently of the two readers.

~~~sh
cargo build --release --locked --example classification_probe
for n in 0 3 5
do
    id=$(sed -n "$((n+1))p" results/pilot90/selection.ids)
    target/release/examples/classification_probe results/pilot90/record.json "$id" \
        "$P90"/session-1/*/0000"$n"/0005/output.step --near-cap >"target/near90-$n.json"
done
jq -s '.' target/near90-0.json target/near90-3.json target/near90-5.json >target/near90.json
cmp results/pilot90/near.json target/near90.json
~~~
