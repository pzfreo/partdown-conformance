# Companion rods in Partdown 2

The [nine pilots](record.json) cover the first, middle and last eligible
lofts and revolutions in ID order, both earlier sphere–rod B9 misses,
and a sphere touching its enclosing rod from inside. Each passed at 1e-7
on the [pinned PartUp CLI](../../../results/main2e65.md#binary) with
Quiddity 0.7.3. The complete selections repeat these pilots.

| First operand | Confirmed at 1e-7 |
|---|---:|
| Ruled loft | 17 |
| Revolved profile | 26 |
| Sphere | 10 |

The first operands are unchanged from 02d7b94f9. The cylinders come
from crossing and rod in upstream/suite/src/generate.rs (lines 5567,
5699, 5786 and 6777) and generate/cuts.rs (line 552). The axial frames
specify the base and direction without a deliberate seam rotation.
The [same checks as the previous round](../crossings/README.md)
cover each cylinder and [all 424 source files](sources.csv). Each
selection keeps the earlier outcome rows in previous.csv.

## Membership controls

For the [two historical B9 misses](../../../results/pilot40/README.md),
call 0004 has new STEP bytes. The [diagnostic](controls.sh) checks the
source and the worker's STEP hash before comparing Quiddity classifications
with the independent sphere and cylinder containment predicates on the
Springcraft sample. The [raw counts](controls.csv) reproduce the earlier
2,332 and 2,132 disagreements before judge excusals. Signed distance
matches all 8,192 points, with no unknown or on-boundary results.

The same diagnostic requires a mixed surface model. It cannot open the
third pilot's pure spherical intersection for that test. In
ball-beside-rod-f1ce128a6c20ee85, the centre of the unit sphere is one
unit from the axis of the radius-two rod and four units from both end
planes. The entire sphere lies inside, touching the wall once. The
offline test checks intersection volume 4π/3 and area 4π. The ordinary
judge still checks point classification.

## Reproduction

Set PARTUP to the pinned executable. Run from the repository root.

~~~bash
set -eu
cargo build --locked --release --bins
r=$(mktemp -d)
p=pilots/cylinders/rods
bash pilots/cylinders/run.sh "$r" rods
bash "$p/controls.sh" "$r" rods | cmp - "$p/controls.csv"
groups=(rods-{pilot,pilot4,pilot40,round1,round4b,round40})
bash pilots/cylinders/run.sh "$r" "${groups[@]}"
bash pilots/cylinders/audit.sh "$r" "${groups[@]}" | cmp - "$p/sources.csv"
bash "$p/controls.sh" "$r" pilot40 round40 | cmp - "$p/controls.csv"
cargo test --locked --release --test results native_rods
~~~
