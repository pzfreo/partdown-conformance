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
