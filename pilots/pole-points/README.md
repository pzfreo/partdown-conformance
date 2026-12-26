# Membership at poles, 26 December 2026 UTC

All [nine IDs](selection.ids) with a recorded point failure from the
[original mass audit](../../results/pilot90/mass.md) are included. There
are two chamfers, three fillets and four spheroid intersections. Keep the
two thin-cap cases separate.

## Independent checks

The [read-only audit](../../examples/classification_probe.rs) replays
17 [ordinary](../../results/pilot90/points.json) and three
[near-blend](../../results/pilot90/near.json) samples of 4,096 points each.
It checks the SHA-256 of each original STEP and compares the new
measurements with the original mathematical membership tests. All
[81,920 replies](controls.csv) agree. OCCT previously agreed on those
same samples. Neither the formulas nor OCCT enter the worker.

## Measurement

The [worker](../../worker/pole_points.rs) reads only Quiddity surfaces
and trim data. The axis runs from the measured pole through the midpoint
of opposite points on its rim. Two full-turn faces with monotone heights
meet at a common latitude. A planar disc or a second pole closes the
other end. A plane normal, if present, must point away from the pole.
The checks on closure, monotonicity and circularity use samples. They
apply to these simple bands and do not certify arbitrary spline faces.

In the open interval between the ends a plane perpendicular to the axis
cuts the solid in a disc with a single boundary in each radial direction.
Bisect the meridian parameter at the query height and compare the point
radius with the surface radius. On a spline chamfer also bisect the
angle parameter to read the radius at the point's own azimuth. Keep
Quiddity's on-boundary replies. Fall back to its classifier for unsupported
shapes or ambiguous distances. No surface is built or edited.

The [first](pilot90-initial.json) and [second](round90-initial.json)
groups gave six passes and three refusals for missing inertia. Both
chamfers and one clipped spheroid had a companion band with a native
area but no complete solid inertia. Extend the [previous quadrature](../pole-mass/README.md)
over the companion face only when the section checks succeed. Use the
full angular knot intervals and the trimmed meridian range. Require the
same convergence, native face area and whole volume checks as before.

## Verified results

All [three](../../results/pilot90/point-retest/record.json) and
[six](../../results/round90/point-retest/record.json) cases passed the
original Springcraft judge at 1e-7 with PartUp 0.2.5 and Quiddity 0.7.3.
All 113 archived export hashes matched. The 24 previously missing
volume and area pairs matched the saved audit exactly.

## Reproduction

Set P90 and R90 to the original pilot90 and round90 recording roots.
The two grouped runs preserve the original order within each batch.

~~~bash
cargo build --release --locked --bins --example classification_probe --example pole_probe
target/release/examples/classification_probe --sections "$P90" "$R90" >target/point-controls.csv
cmp target/point-controls.csv pilots/pole-points/controls.csv
for g in pilot90 round90; do
  target/release/partdown-corpus run results/$g/point-retest/selection.ids target/points-$g --normals --closest --screw --sweep --sweep-path
done
target/release/examples/pole_probe --retest target/points-{pilot90,round90} >target/point-mass.csv
grep -Ff <(cat pilots/pole-points/selection.ids; echo 'id,call,sha256') pilots/pole-mass/controls.csv >target/point-expected.csv
cmp target/point-mass.csv target/point-expected.csv
~~~
