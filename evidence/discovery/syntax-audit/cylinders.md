# A direct two-point cylinder in Partdown 2

The [stick](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/spinner/models/cabin99/n_stick.part.txt#L1-L8)
uses a two-station tube with diameter 18 as the sole modelling operation.
The endpoints differ in both X and Z. Revision dated 24 December 2026,
no detected root licence. The [sweep reference](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/sweeps.md)
distinguishes a circular section specified directly and the optional
wall that makes it hollow. Revision dated 25 December 2026, Apache-2.0.
Both public sources reviewed from the pinned survey on 26 December 2026 UTC.

[Springcraft's cylinder](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/model.rs#L154-L159)
takes a base O, unit direction Z, radius r and height h.
The same inputs in endpoint form are O, O+hZ and diameter 2r.
Only these three arguments go to the Partdown operation. No profile,
stand-in, wall or additional edit is involved. For h and r positive the
solid has volume πr²h, surface area 2πr(h+r) and centroid O+(h/2)Z.

Coincident endpoints preserve zero height. A zero or negative diameter
preserves the sign of the corresponding radius. A negative height would
merely reverse the axis in this notation, so the translator declines
that mapping. Springcraft's invalid cylinders supply zero height or a
nonpositive radius. No local size check decides if PartUp refuses one.

Enable --cylinder on direct constructor selections. Leave the capability
off for replay of selections recorded using Springcraft's cylinder
stand-in. Do not use an extrusion as a retry after failure.

## Independent check on PartUp 0.2.5

The [rod](rod.part) has axis vector (3,4,0), length 5 and radius 2.
The expected mass properties for unit density are volume 20π,
surface area 28π and centroid (3.5,5,4). Quiddity 0.7.3 reported
62.83185307179588, 87.96459430051425 and (3.5,5,4) on one valid solid
with no unresolved faces. This is an original control, outside the score.

~~~sh
partup build evidence/discovery/syntax-audit/rod.part -o target/rod.step
cargo run --locked --release --example inspect_export -- target/rod.step
~~~

## Cylinder operands after round 104

On 26 December 2026 UTC the original list
was obtained from the assessed IDs at commit 6fc99089e whose program
index recorded `cylinder -> extrude`. The 888 historical cases initially retained
the inputs used to obtain their marks. Revision f5686e902 preserves
the original list. The [current list](legacy-cylinder-inputs.ids) shrinks
as direct programs replace earlier selections after verification. The list only controls static
reproduction. It is never consulted by the compiler worker or the judge.
The [offline check](../../../tests/results.rs) verifies every listed ID
has a report and that no other ID uses that alternative.

All remaining 159 cases with this alternative switched to the two-point
operation above, changing 377 standalone files. The conversion compared
each previous index with the new one, removing only the cylinder
alternative. Each changed file has one tube per removed alternative.
No inventory row changed. This includes partial inputs, which still
lack another operation. Enabling a constructor does not complete them.

Use `--cylinder` for these selections. It advertises a direct constructor
to Springcraft so that the original cylinder, including one inside a
compound operand, reaches the worker. This changes the request stream.
Keep the original capability flags when reproducing older selections.

## Direct cylinder pairs

The [coaxial, crossing and parallel retests](../../../pilots/cylinders/README.md)
replace 110 historical IDs with 880 programs using two-station tubes.
All 110 passed at 1e-7. At this stage 778 archived IDs retained their
prior inputs and original assessments. A retest records new evidence
for the same ID. It cannot add a second pass to the ledger.

The [nearly equal, near-tangent and cone-cylinder groups](../../../pilots/cylinders/limits/README.md)
migrated another 90 cases and 150 cylinder operands. The other 30
operands preserve Springcraft's cone revolutions. All 90 passed at
1e-7. This leaves 688 cases in the historical list.

The [contact expansion](../../../pilots/cylinders/contact/README.md)
replaced 74 cylinders in 61 more cases. There are 627 historical IDs
left. Nine tangent exports stopped in PartUp before measurement.

The [joint](../../../pilots/cylinders/joints/README.md) and
[bore](../../../pilots/cylinders/bores/README.md) confirmations moved
170 further cylinders in 110 cases to direct tubes. All passed at 1e-7.
The historical list now contains 517 IDs.

All [55 range](../../../pilots/cylinders/ranges/README.md) and
[36 profile](../../../pilots/cylinders/profiles/README.md) confirmations
passed with 129 more native cylinders. This leaves 426 historical IDs.

The [seam, separation and cylinder-end retests](../../../pilots/cylinders/seams/README.md)
confirmed 32 passes with 38 native cylinders. The historical list now
contains 394 IDs.

The [46 Boolean chains](../../../pilots/cylinders/chains/README.md)
confirmed 575 native cylinders. The [40 offset stocks](../../../pilots/cylinders/stock/README.md)
each use one native cylinder. Their missing edits remain in B.
The historical list now contains 308 IDs.

The [crossed-cylinder checks](../../../pilots/cylinders/fillets/README.md)
confirmed 12 passes and eight stocks before variable fillets. The
288 remaining IDs include ten pipe tees whose intentional cylinder
frame rotation is absent from the two-point form. Preserve the frame
for all ten. Keep three native tee comparisons separate.

The [drilled rim confirmations](../../../pilots/cylinders/rims/README.md)
retained 40 passes with 96 native tubes, leaving 248 historical IDs.

The [cylinder crossings](../../../pilots/cylinders/crossings/README.md)
retained 38 passes. The 210 historical IDs left include ten tee cases
where seam placement must be preserved.

The [companion rods](../../../pilots/cylinders/rods/README.md) retained
53 passes, including the two sphere intersections checked against 8,192
points. This leaves 157 historical IDs, all previously passing.

The [end treatments](../../../pilots/cylinders/ends/README.md) retained
26 passes, including nine exact and near-limit rounds. There are now
131 legacy IDs, of which ten require deliberate seam placement.

The [nearest-point and normal cases](../../../pilots/cylinders/queries/README.md)
retained 25 passes. Of 888 historical IDs, 106 still use the extrusion
alternative, including the ten seam-sensitive tees.

The [boundary, bounds and self-Boolean cases](../../../pilots/cylinders/bounds/README.md)
retained 18 passes. There are 88 historical IDs left, ten of which
have deliberate tee seams.

The [recut bores, clearances and touching profiles](../../../pilots/cylinders/clearance/README.md)
retained 15 passes, leaving 73 archived IDs including the ten tee exceptions.

## Cylinder junctions, 26 December 2026

[Twenty junction requests](../../../pilots/cylinders/junctions/README.md)
use native tubes on the original axes. The fillet steps and selectors
are unchanged. All nine pilots passed. The full selection gave 18
passes and two third-fillet refusals under [PartUp #135](https://github.com/pzfreo/partup/issues/135).
The earlier extrusions remain in history. Of 888 archived IDs, 835
have migrated. The 53 remaining include ten tee seam cases.

## Horn crossings, tangent voids and fitted pins, 26 December 2026

[Four horn crossings and six tangent cavities](../../../pilots/cylinders/voids/README.md)
retained their passes with direct tubes. This brings the total migrated
to 845. Of the 43 remaining, four are fitted pins. The three pin pilots
are diagnostic only. One exact fit passed after adding an upper bound
on the gap from a common ray after an empty intersection. One oversize
fit has conflicting reader marks and remains unresolved. Keep the four
prior records distinct from the new interference-enabled pilots.

## Fitted pins after the exact trim audit, 26 December 2026

The four remaining pin substitutions have now been [confirmed](../../../pilots/cylinders/voids/README.md#exact-circular-trims)
at 1e-7 including interference. The discrepancy above was a measurement
fault. Quiddity's planar check found crossing chords on nested circles.
The harness retains its topology and flagged-face records and proves
circle containment and winding directly from the same Quiddity export
readings. All 4,096 membership controls agree with Springcraft. The
migration now covers 849 of 888 IDs. The other 39 include ten pipe tees
with intentional frame rotation.

## Off-axis fillets and random chains, 26 December 2026

[All 29 eligible cases](../../../pilots/cylinders/mixed/README.md)
passed with 35 native cylinders. The first stock of each off-axis pair
uses a single tube. Springcraft's mathematical comparison solid is
not a second requested stock. The 23 chains use 29 tubes across their
two operands.

This accounts for all 888 archived IDs. Of 878 migrated to native tubes,
819 passed, 48 have stock only and 11 exposed PartUp issues. The ten
remaining [pipe tees](../../../pilots/cylinders/fillets/README.md#why-the-pipe-tees-stay-separate)
vary a rotation about the cylinder axis. Preserve the supplied
alternative until a direct constructor conveying that frame is evidenced.
Use the original recorded capabilities when replaying older results.
