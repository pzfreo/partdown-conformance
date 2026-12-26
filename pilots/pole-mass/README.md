# Quiddity measurements at poles, 26 December 2026 UTC

The [original comparison](../../results/pilot90/mass.md) identified 68
missing mass queries across 24 IDs. These cases include operations on
whole spheroids, intersections with boxes and finished caps. The [scalar
controls](controls.csv) cover all 68 calls on the original STEP bytes.
Only the 13 cases with no further known discrepancies entered this round.

## Reader boundary

The [worker](../../worker/pole_mass.rs) uses Quiddity 0.7.3 to read
PartUp 0.2.5 exports. Native mass and inertia results take priority.
If there is no mass, the fallback requires a valid solid, no volume
refusal, and at least one unavailable face measurement. It keeps the
native measurements of all other faces. A missing face must be a
surface of revolution with a pole at one end, a full turn and a single
trim loop with two opposite uses of the same meridian. A net or
integration refusal disqualifies the face.

Quiddity inverts the endpoints of the seam to obtain the meridian
bounds. The worker checks that the two sides coincide, one end collapses
and the other boundary samples lie on a common latitude. This handles
a rim split across two edges. It does not assume the whole surface
domain in the meridian direction. The checks use samples and are
limited to these simple trims. The worker never edits a face, inserts
a cap or takes a dimension from the case or an expected answer.

## Integration

For position X and surface derivatives Xu and Xv from Quiddity, integrate
the norm of Xu × Xv for area and X · (Xu × Xv) for flux. The sign of
each flux follows the orientation of the imported face. The divergence
theorem gives volume as one third of the total outward flux. Use an
eight-point Gauss–Legendre rule along each parameter, splitting at the
spline knots. Double the subdivisions through eight per span and require
successive area and flux estimates to agree within 1e-10. This is a
numerical convergence check. The judge retains its own tolerances.

[Volume and area alone](scalars-only.json) left all nine pilots refused.
The judge also requires the centroid and inertia. With x measured
relative to a nearby origin and f a homogeneous polynomial of degree k,
div(x f) = (3 + k) f. Use f = 1, each coordinate, then each distinct
coordinate product to get the ten integrals for volume, first and second
moments. On planar faces the normal component of x is constant, so
Quiddity's face moments suffice. On a full toroidal fillet band the
worker checks the parameter bounds and verifies integrated area against
the reader. Each curved face must converge after subdivision, and the
resulting volume must agree with the separately accumulated scalar
volume. Centre the second moments at the measured centroid, then form
the inertia tensor as the trace times the identity minus the matrix of
central second moments. The existing parallel-axis calculation combines
solids.

## Independent checks

The [audit](../../examples/pole_probe.rs) verifies STEP hashes before
measuring. It compares against the [independent formulas](../../results/pilot90/mass.md#independent-calculations)
only after measurement. Across 68 calls the largest absolute errors
were below 3e-9 mm³ and 1.2e-9 mm². These include two very thin caps
with other unresolved checks. Agreement on these scalars alone cannot
establish a pass.

For the 19 whole spheroid operands the known centre is the frame origin.
With equatorial radius a, polar radius b and unit axis z, the centroidal
inertia tensor at unit density is V((a² + b²)I + (a² − b²)zzᵀ)/5.
This follows by scaling the unit ball, where the integral of each squared
coordinate is one fifth of its volume. The largest centre error was
below 6e-15 mm and the largest tensor component error below 1.4e-11 mm⁵.
No secondary-reader values enter the primary measurement.

## Pilot selection

Group the 13 IDs by the number of originally missing calls per case
(one or two, three, five). Select the first, middle and last sorted ID
in each group. The [nine pilots](record.json) include the moved cap
fillet, whole operands, differences, unions and a moved intersection.
The [other four](expansion.ids) complete the mass-only group.

## Verified results and reproduction

All thirteen passed the original judge at 1e-7 in fresh runs of
[two](../../results/pilot90/pole/record.json) and
[eleven](../../results/round90/pole/record.json). Only these dedicated
retests count. All 129 archived STEP hashes matched. All 39 previously
missing readings reproduced the controls exactly. Nine other IDs have
separate point classification issues and two involve thin caps.
Their original verdicts stand. The earlier paired reports retain both
readers' results.

Use the pinned tools with PARTUP configured and fresh recording paths.

~~~sh
cargo build --release --locked --bins --example pole_probe
target/release/partdown-corpus run pilots/pole-mass/selection.ids target/nine-poles --normals --closest --screw --sweep --sweep-path
for g in pilot90 round90; do
  target/release/partdown-corpus run results/$g/pole/selection.ids target/check-$g --normals --closest --screw --sweep --sweep-path
done
target/release/examples/pole_probe --retest target/check-pilot90 target/check-round90 >target/pole-recheck.csv
grep -Ff <(cat pilots/pole-mass/{selection,expansion}.ids; echo 'id,call,sha256') pilots/pole-mass/controls.csv >target/pole-expected.csv
cmp target/pole-recheck.csv target/pole-expected.csv
~~~

For the read-only audit of all 68 calls, set P90 and R90 to the original
primary recording roots as in the [mass investigation](../../results/pilot90/mass.md).

~~~sh
target/release/examples/pole_probe "$P90" "$R90" >target/pole-controls.csv
cmp target/pole-controls.csv pilots/pole-mass/controls.csv
~~~
