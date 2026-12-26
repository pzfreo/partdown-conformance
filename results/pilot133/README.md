# Teeth, twisted profiles and inserts

> The two inserts now pass. See [opposite knurl winds](#opposite-knurl-winds).
> The initial B assessments below predate the left-hand mapping.

Take first, middle and last sorted IDs in each group. Seven gears or
meshing pairs stop at [weighted flank segments](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts.rs#L499-L648).
Their tangent intersections and individual weights define the tooth.
The [profile review](../../evidence/profile-gaps.md#rational-conics)
does not establish how to specify these noncircular segments.

The rack, sprocket and timing pulley passed at 1e-7. The third group
requires [gear twist](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts.rs#L715-L740)
or [opposite knurl twists](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts/fasteners.rs#L434-L515).
A straight path alone leaves the section rotation unspecified. For
example the left gear turns −0.34641 radians along its axis. The
[public sweep examples](../../evidence/discovery/README.md) do not
establish prescribed rotation along a line. Both inserts stop after
two stock programs. All 14 pilot inputs matched. Record these gaps
as B, including the right gear that needs both a conic and twist.

All four [follow-ups](../round133/record.json) stopped before a
compiler call at the same rational conic requirement. In total three
passed and ten remain B.

Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot133/selection.ids target/p133 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
target/release/partdown-corpus run results/round133/selection.ids target/exp133 --normals --closest --screw --sweep --sweep-path --cylinder --step-input
~~~

## Opposite knurl winds

The [Partdown 2 grammar](https://github.com/pzfreo/partup/blob/30aa4c30c5a099101f3ab23a4dbec81b8f5b87d6/docs/guide/partdown-2/reference/sweeps.md#L5-L11)
includes hand for both section sweeps and cuts. The [winding convention](https://github.com/pzfreo/partup/blob/30aa4c30c5a099101f3ab23a4dbec81b8f5b87d6/docs/guide/partdown-2/reference/sweeps.md#L132-L160)
reverses rotation for `hand: left` (Apache-2.0, revision and access
26 December 2026 UTC). This is public implementation documentation.
See also the [independent positive examples](../../evidence/discovery/helical-motion.md).
The tagged PartUp 0.2.5 CLI compiled both winds.

Springcraft supplies a straight cubic path with increasing axial controls.
For signed twist θ and height h, section rotation at height z above the
base is θz/h. Use |θ|/(2π) turns, positive pitch 2πh/|θ| and left hand
when θ is negative. This preserves the section, including the inner circle.
A change of rigid frame alone would preserve handedness.

The [nine-case pilot](../../pilots/left/record.json) includes the three
affected programs and the first, middle and last sorted IDs from both
sweeps-twisted and sweeps-spline. Both 64-turn controls and the 16-turn
control passed. All three curved paths remain unsupported. The controls
retain their original round 85 records in the case index.

The [confirmation](left/record.json) gives both M3 and M5 passes on B1,
B14 and B15 with Quiddity 0.7.3. The largest absolute volume difference
was below 2.6 × 10⁻¹¹ mm³ and neither insert misplaced any of its 4,096
sample points. The left-hand gear reaches a different gap. Its profile
contains 280 rational segments with weights strictly between zero and
one. All eight unresolved gear cases still require weighted flanks.

Volume cannot distinguish opposite winds. For each of the 18 teeth,
[Springcraft](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/parts/fasteners.rs#L410-L515)
places its two tip corners at 5/8 and 7/8 of a tooth pitch. The
[diagnostic](../../examples/knurl.rs) adds the signed advance
±h tan(30°)/r to each angle, where r is the band root radius. It checks
the nearest Quiddity STEP vertex at the exit of each band on the tool,
its first union and the finished insert. The [432 checks](../../pilots/left/knurl.csv)
give maximum error below 3.2 × 10⁻¹⁵ mm. Reversing the predicted wind
gives a maximum error over 0.11 mm in each of the 12 comparisons.
This diagnostic is separate from the judge.

~~~sh
cargo build --release --locked --bins
d=pilots/left
work=$(mktemp -d)
flags=(--normals --closest --screw --sweep --sweep-path --cylinder --step-input)
target/release/partdown-corpus run "$d/selection.ids" "$work/nine" "${flags[@]}"
target/release/partdown-corpus run results/pilot133/left/selection.ids "$work/three" "${flags[@]}"
for group in nine three; do
    bash "$d/check.sh" "$work/$group" | cmp - "$d/sources.csv"
    cargo run --release --locked --example knurl -- "$work/$group" | cmp - "$d/knurl.csv"
done
~~~

## Nominal gear controls

The [Partdown 2 section comparison](../../pilots/gear-profiles/README.md)
checked the eight remaining gear IDs on the 16b827ee CLI. The exported
sections differ from the specified weighted curves. The diagnostic
programs contribute no benchmark marks.
