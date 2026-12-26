# Perpendicular cylinders and rod nodes

The [nine pilots](record.json) repeat the original three IDs per family
with [two-station tubes](../../../evidence/discovery/syntax-audit/cylinders.md).
The endpoints are the original base and base plus height times the local
unit axis. The diameter is twice the requested radius. No orientation,
position or near-contact offset is rounded. The previous inputs at
6c3cbfd6d used Springcraft's cylinder extrusion alternative.

All 60 confirmations passed at 1e-7, including the nine pilot repeats.
There are 20 centred pairs, 24 near-Steinmetz pairs and 16 rod nodes.
All [480 sources](sources.csv) matched the actual PartUp inputs.

## Independent checks

For each of the 120 cylinders, check the centre halfway along the axis,
volume πr²h and area 2πr(r+h) against the measured STEP properties.

For the 20 centred Steinmetz pairs, the two equal cylinders have length
4r and perpendicular axes through the origin. Neither end cap clips
the overlap. At coordinate y normal to both axes the common section
is a square of side 2√(r²−y²). Integrating 4(r²−y²) from −r to r
gives volume 16r³/3. On one cylinder a strip at angle θ contributes
area 2r|cos θ| times r dθ. Its integral is 8r², giving 16r² for both
surfaces. Subtract the overlap volume and area from the sums for the
union. Each difference loses one half of the common boundary and gains
the other half, so its area equals the original cylinder area.

The regression checks these identities on both operand orders for
intersection and subtraction, on the rigidly moved intersection, and
on the union before and after STEP round trip. These additional checks
leave the Springcraft judge and its tolerances unchanged. The centred
identities do not apply to the offset axes or general rod pairs.

## Reproduction

Use the [2e65acf4 executable](../../../results/main2e65.md#binary) as
PARTUP and Quiddity 0.7.3. From the repository root run the pilots
before the four confirmation selections.

~~~bash
set -eu
cargo build --release --locked --bins
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" joints
bash pilots/cylinders/run.sh "$r" pilot25 round25 pilot33 round33
bash pilots/cylinders/audit.sh "$r" pilot25 round25 pilot33 round33 | cmp - pilots/cylinders/joints/sources.csv
cargo test --locked --release --test results joint_pilots_repeat
~~~
