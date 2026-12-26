# Partdown 3 hole entry controls

26 December 2026 UTC. All nine [PartUp 1ce74656](../../main1ce7/README.md)
builds produced one valid solid. Quiddity 0.7.3 matched volume, area
and all centroid coordinates within 1e-7 absolute, and all 60 point
classifications agreed. [Recorded hashes and measurements](measurements.csv)
are independent controls with no Springcraft IDs. The [public robot
evidence](../../../evidence/discovery/dec26/selectors/README.md)
supports the entry sides and the local coordinate convention.

The stock is 24 × 18 × 8, centred in XY with its base at zero. Each
through bore has radius 1. Top entries have one recess at (5,i), bottom
entries have two at ±(5,−i) in world XY, where i is 1, 2 or 3. The
bottom controls intentionally use input locations ±(5,i). Test the
centre at mid-height for void and the Y-reflected centre for material.
At radius 2, test 0.25 inside the entry for void and 0.25 inside the
opposite side for material. This catches mirrored holes even when the
total mass and centroid are unchanged.

## Independent arithmetic

The block volume is 3456 and its area is 1536. Each through bore removes
8π with first Z moment 32π. For a radius 3 counterbore of depth i the
annulus removes an additional 8πi at height i/2 or 8−i/2. The net area
change per hole divided by π is 2(8−i) + 6i + 8 − 10 = 14 + 4i.
For the countersink the radius varies as 3−z from z = 0 to 2.
Integrating (3−z)²−1 gives 20/3. Weighting by z gives 4. The through
bore wall below the cone in local drilling coordinates contributes 12π,
the frustum contributes 4π√8 and the two openings remove 10π.
Subtract the removed first moments before dividing by residual volume.

The [checker](../../../examples/qualified_holes.rs) reads only STEP.
Use the pinned CLI from the repository root. Fresh exports may have
different timestamps.

~~~bash
set -eo pipefail
d=pilots/v3/qualified-hole
echo "b3bc084a53d772f301a624726a04931e99ab3a4b01e6e5d6baa957657dfebaba  $PARTUP" | sha256sum -c -
w=$(mktemp -d)
for f in "$d"/*.part; do
  "$PARTUP" build "$f" -o "$w/$(basename "$f" .part).step"
done
cargo run --quiet --locked --release --example qualified_holes -- "$w"
~~~
