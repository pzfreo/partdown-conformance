# Nine compiler pilots

The three lofts passed on [PartUp 0.2.5](../partup-025.md). The following record documents 0.2.4.

[Selection](../../pilot.ids) · [Original judge record](record.json) ·
[Standalone replay](replay.json) · [Run instructions](../../README.md#run-the-compiler-benchmark)

Tested 25 December 2026 UTC on Linux x86-64 with PartUp 0.2.4 from the
[tagged wheel build](https://github.com/pzfreo/partup/actions/runs/51825218332),
commit e6ebf4b71843872f512358eb67f0a4e665521980. Executable SHA-256
`e48c0e643ab319d069cd6c4dfc649623d335c6a881ac3401ed39b2edf022811c`.
Quiddity 0.7.3 read the exports. The original Springcraft 3.1.1 judge
ran the first, middle and last sorted IDs from each family. STEP import
was disabled because this CLI rejects sibling STEP files.

| Family | Record | Replay |
|---|---|---|
| box-box | 3 strict passes | 3 strict passes |
| fillet-rims | 3 strict passes | 3 strict passes |
| lofts | 3 unsupported | 3 unsupported |

[Original case outcomes](outcomes-0.2.4.csv) distinguish the six passes from the three
PartUp issues. Springcraft records the latter as unsupported. The compiler
rejection below establishes the cause before Quiddity is involved.

Each run made 113 modelling calls beyond calibration. There were 105 STEP
exports, five explicit empty intersection responses for the disjoint box pair
and three compiler refusals of moved lofts. All six passes met 1e-7.
The box pair 792f0c197b4f2f93 has separated Y intervals [9.5,15.5] and [6,7].
The explicit empty response is consistent with that geometry.

## Why the three lofts remain open

The unplaced lofts build. For the moved intersection Springcraft first
requests the moved operand. Both section planes have identical axes and
their origins differ by the section height times the common normal.
PartUp reports `expected parallel independent loft planes` on that operand,
so the moved intersection cannot proceed. The judge records unsupported.
Each link below is the complete input at the failing call.

* [lofts-00ec5de2ad180fe1](lofts/lofts-00ec5de2ad180fe1.part)
* [lofts-76bae6d37c413dfb](lofts/lofts-76bae6d37c413dfb.part)
* [lofts-f8af4eccce8c9289](lofts/lofts-f8af4eccce8c9289.part)

See [PartUp #20](https://github.com/pzfreo/partup/issues/20) and the public
[placed loft](https://github.com/gerardoortega74-rgb/volante-de-badminton-3d/blob/7beab763981e05a3464361725a39c6c428eeb160/project/cuerpo.part.txt#L31-L33),
accessed 24 December 2026 UTC, no root licence identified.
No alternative geometry was attempted. This small selection cannot
establish a full-corpus score.
