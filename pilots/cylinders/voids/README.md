# Horn crossings, tangent cavities and fitted pins

The [nine pilots](record.json) used the [pinned PartUp CLI](../../../results/main2e65.md#binary)
and Quiddity 0.7.3 with interference enabled. None of these cases
specifies a cylinder seam as a test condition.

| Family | First three pilots | Same exports after harness fix | Confirmed at 1e-7 |
|---|---|---|---|
| Horn tori | Three passes | Three passes | 4 of 4 |
| Void touching skin | Three passes | Three passes | 6 of 6 |
| Clear inside the box | Pass, refusal and failure | Two passes and a failure | 4 of 4 after exact checks |

The first two rows cover the complete sets of cylinder substitutions in
those families. [All 80 sources](sources.csv) match actual build inputs.
Prior reviews remain in each confirmation directory, including the earlier
horn ray and tangent void retests. The counts replace ten earlier passes.

## Independent checks

* [Horn torus](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L415).
  The profile disc and circumference travel 2πρ about the axis.
  Volume is 2π²ρ³ and surface area 4π²ρ². Only the crossing rod changes.
* [Tangent void](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/cuts.rs#L373).
  The through cut removes 200π from the block, removes two caps of
  total area 50π and adds wall area 80π. The internal rod removes
  24π from the cube and adds 32π of inner surface. Tangent lines
  have zero area. The reverse difference is empty in both cases.
* [Fitted pin](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/asked.rs#L290).
  The shared length is 8 and the common volume is 8π(r² − 4).
  Earlier primary records did not include the optional interference query.
  The four previous fitted-pin passes remain archived with the
  new interference-enabled runs.

## Original pin diagnostics

For d4a43c5d3b84f719 the exact fit has zero volume in common. The old
centroid separation test could not certify its gap. The harness now
requires an explicit empty intersection before using two trimmed STEP
boundary hits on the same unit ray to bound the gap. It accepts only
floating point roundoff and returns the measured distance. Other
unproven gaps still fail. The [recorded hits](contact.json) differ by
4.44 × 10⁻¹⁶ mm. Both lie at distance 2/√(1 − zₓ²) from the common
centre along X, where zₓ is the cylinder axis X component.
The [replay](replay.json) changed only that case's outcome.

For d3971312fb012d5d Quiddity reports invalid solids on both intersection
orders and on the reverse difference, plus an ambiguous point. OCCT
7.8.1 passed its [same-byte diagnostic](comparison.json). OCCT does
not supply the optional interference query. Both volumes agree with
the exact ring formula within 1e-10. Mass alone cannot settle B1 or B9.
The oversize pin eadc16d7a17acb02 passed both
primary runs. No PartUp attribution or reader substitution.

## Exact circular trims

For d3971312fb012d5d, Quiddity 0.7.3 accepts the topology. Its
planar validity check uses sampled polygons. A chord of a regular
256-gon of radius 2.0001 dips inward by 2.0001(1 − cos(π/256)),
about 0.000151 mm. This exceeds the 0.0001 mm wall. The relative
sampling angles matter. The [face audit](faces.csv) found 512 polygon
crossings per flagged face on six faces across three exports. The
moved ring has none. The underlying circles cannot cross because
the measured centre offset is below 2 × 10⁻¹⁵ mm in every pair.

The [worker](../../../worker/annulus.rs) uses only Quiddity readings.
It requires valid topology and examines every flagged face. Both
wires must be single closed circles on the plane with correct winding.
The inner radius plus centre distance must be strictly below the outer
radius with a margin exceeding 10⁻⁹ mm. Only proven polygon crossings
qualify for correction. Other failures remain failures. Measurement
logs retain the native invalid face indices. This changes no judge
threshold and makes no change to STEP geometry.

The false validity failure also prevented the oriented membership
reader from running. [All 4,096 points](points.csv) now agree with
Springcraft before any boundary excusals. The raw classifier had 29
differences including unknowns. The [corrected replay](validated.json)
passed all nine cases at 1e-7. As expected, replay against the first
archive returns a verdict mismatch for the two corrected cases.

Fresh builds confirmed all four pins, matching [32 sources](pins.csv).
Both exact fits and both oversize fits passed B1, B9 and B27. For
r > 2 the intersection has area 2π(r² − 4) + 16π(r + 2).
The exact fits have empty solid intersections. The original Quiddity
and OCCT marks remain separate. To reproduce the earlier comparison
run the first nine with worker 3dc5db1cf and use the repository's
second-opinion command on that recording.

## Reproduction


Build [ring.part](ring.part) and [pin-minus-plate.part](pin-minus-plate.part)
with `partup build FILE` in a fresh directory and compare the STEP hashes
to calls 0004 and 0007. The [reverse order](reverse-ring.part) is call
0005. Both readers accept the [moved ring](moved-ring.part) at call
0010. All three ring files have one closed shell, four faces, six edges
and four vertices. Equal counts alone cannot establish trim validity.
To repeat from the repository root, set PARTUP
to the pinned binary. The current run should match validated.json by verdict.
The first pilot used the worker at 3dc5db1cf.

~~~bash
set -eu
cargo build --locked --release --bins --example membership --example annular_faces

r=$(mktemp -d)
groups=(voids-{pilot,round}{81,82})
bash pilots/cylinders/run.sh "$r" voids "${groups[@]}"
bash pilots/cylinders/audit.sh "$r" "${groups[@]}" | cmp - pilots/cylinders/voids/sources.csv
bash pilots/cylinders/run.sh "$r" pins-{pilot,round}40
bash pilots/cylinders/audit.sh "$r" pins-{pilot,round}40 | cmp - pilots/cylinders/voids/pins.csv
d=("$r"/round40/session-1/*/00000)
target/release/examples/annular_faces "$d"/{0004,0005,0007,0010}/output.step | cmp - pilots/cylinders/voids/faces.csv
echo "clear-inside-the-box-d3971312fb012d5d native-pin 0004 $d/0004/output.step" >"$r/ring.path"
target/release/examples/membership "$r/ring.path" | cmp - pilots/cylinders/voids/points.csv
cargo test --locked --release --test results fitted_pins
cargo test --locked --release --test results horn_and_tangent
cargo test --locked --release --test results pin_diagnostics
~~~
