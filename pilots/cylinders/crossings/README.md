# Cylinder operands crossing other solids

The [nine pilots](record.json) used three IDs per family. All nine passed
and repeated at 1e-7 in the complete eligible selections on the
[pinned PartUp build](../../../results/main2e65.md#binary) with Quiddity 0.7.3.

| First operand | Confirmed | Pilot IDs included |
|---|---:|---:|
| Stacked boxes | 7 | 3 |
| Helices | 23 | 3 |
| Sweeps | 8 | 3 |

Relative to 22a549dc8 every first operand program is byte-identical.
Springcraft generates the second operand with an axial frame and no
deliberately rotated seam (upstream/suite/src/generate.rs lines 5567–5582,
5746–5782, 5870–5898 and 6353–6390). A constant tube of diameter 2r
between O and O + hZ specifies exactly this cylinder. The offline test
checks each cylinder's volume πr²h, area 2πr(r + h) and centroid O + hZ/2.
Springcraft judges the results of the Boolean operations as before.

[Source hashes](sources.csv) cover all 304 calls. The [previous inputs](previous)
preserve the changed programs for four historical sweep reproductions.
Set PARTUP to the pinned binary and run from the repository root.

~~~bash
set -eu
cargo build --locked --release --bins
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" crossings
groups=(crossings-{pilot,round}{16,69,77,81})
bash pilots/cylinders/run.sh "$r" "${groups[@]}"
bash pilots/cylinders/audit.sh "$r" "${groups[@]}" | cmp - pilots/cylinders/crossings/sources.csv
cargo test --locked --release --test results crossing_cylinders
~~~
