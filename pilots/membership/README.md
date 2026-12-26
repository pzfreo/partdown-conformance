# Oriented point membership, 26 December 2026 UTC

These [nine pilots](selection.ids) cover the remaining known point
classification failures. The [archive list](archive.txt) identifies
the original case, result group and call for every control.

| Sample group | Cases | Points | Original diagnosis |
|---|---:|---:|---|
| Sphere with rod and quarter turn | 3 | 12,288 | [Sphere](../../results/pilot40/README.md), [turn](../../results/pilot71/README.md) |
| Thin annuli and Boolean chain | 3 | 12,288 | [B9](../../results/chain-points.md) |
| Turned profile and ring finishes | 3 | 24,576 | [B15](../../results/chain-points.md), [ring joints](../../results/pilot130/ring-points.md) |

## Controls

The [diagnostic](../../examples/membership.rs) regenerates each B9
sample over the overlap bounds. Each B15 case adds a second sample
near the changed material. All 49,152 [measured answers](controls.csv)
match Springcraft's mathematical containment checks. Quiddity 0.7.3
alone gave 9,697 differences including unknowns. No point received a
native on-boundary reply. The controls compare individual points before
any judge excusals. No reader gets to see the expected answer.
Historical OCCT answers and timeouts remain in the linked reports.

## Measurement

The [worker](../../worker/membership.rs) uses only the STEP surfaces,
trims, orientations and validity returned by Quiddity. It keeps native
on-boundary replies and the original classifier for unsupported or
ambiguous measurements. The checks cover these limited arrangements.

* For the two outward sphere and cylinder faces the interior satisfies
  both signed distance inequalities. On a coaxial annulus there are
  two end planes and the inner cylinder has reversed orientation.
  Use the maximum signed gap over the four boundaries.
* For the quarter turn use Quiddity's clean intersections. Check both
  directions of each line and reject inconsistent crossing sequences.
* On the turned fillet chain check that full-turn faces are bounded by
  latitudes and a repeated meridian. Test each ray hit against the
  measured meridian range. Exclude reflected torus roots that do not
  evaluate back to the reported point on the surface.
* For the cone chain and ring joints invert Quiddity's edge samples
  in face parameters, unwrap periodic coordinates and use the even-odd
  rule on the closed loops. For the ring joint each torus covers the
  complement of its contact loop. Ignore repeated seams and check that
  the spline trims follow the boundary of their parameter domains.
  Use Quiddity's NURBS intersections directly on those faces.

From empty space, a line must alternate between entering and leaving.
At each hit the sign of the dot product of the ray with the outward
normal identifies the direction of crossing. Discard grazing, close
or inconsistent crossings. A line votes only when its two halves
agree. Stop after three unanimous lines or use up to twelve directions
with a minimum majority of two. The sampled trim checks do not certify
general spline topology. No Springcraft tolerance is changed.

## Judge results

All nine passed at 1e-7 with PartUp 0.2.5 and Quiddity 0.7.3.
All 102 hashes matched the earlier comparison records, including all
22 calls from the Boolean chain previously run on PartUp 0.2.4.
B9 passed for all six intersections. B15 passed both sample groups
for each of the three finishes. These cases exhaust the outstanding
point misses in the selected families.

* Sphere and annulus groups in [pilot40](../../results/pilot40/membership/record.json) and [round40](../../results/round40/membership/record.json)
* [Quarter turn](../../results/pilot71/membership/record.json) and [Boolean chain](../../results/round8/membership/record.json)
* [Turned fillets](../../results/round34/membership/record.json), [ring chamfer](../../results/round128/membership/record.json) and [ring fillet](../../results/pilot130/membership/record.json)

## Reproduction

From the repository root with PartUp 0.2.5, use a new output directory.
The [script](run.sh) preserves the enabled operations for each group.
Only the Boolean chain previously ran on PartUp 0.2.4.
The [check](check.sh) verifies every recorded comparison hash before
the point replay. This includes the calls without classification.
The original primary directories can be used instead if named by group
and containing the original order.ids and session-1 directory.

~~~bash
cargo build --release --locked --bins --example membership
bash pilots/membership/run.sh target/repeat-membership
bash pilots/membership/check.sh target/repeat-membership >target/membership-paths
target/release/examples/membership target/membership-paths >target/membership.csv
cmp target/membership.csv pilots/membership/controls.csv
~~~

The two sphere–rod cases were [confirmed with native rods](../cylinders/rods/README.md).
The original controls above refer to the earlier STEP bytes. The point
counts agree between the two runs.
