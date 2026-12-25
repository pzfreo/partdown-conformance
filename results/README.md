# Reviewed Springcraft cases

These batches use [the pilot toolchain](pilot/README.md) and the original
Springcraft 3.1.1 judge. The [run instructions](../README.md#run-the-compiler-benchmark)
apply to each selection. Run from the repository root. For example,

~~~sh
target/release/partdown-corpus run results/round1/selection.ids target/repeat-round1
cargo test --locked --release --test results -- --nocapture
~~~

The second command checks the saved records offline. It verifies unique
membership against the 5,217 IDs, selection order, raw verdicts, evidence
paths and the geometry of the rejected loft planes. Each directory contains
the original judge report in record.json and a per-ID assessment in
outcomes.csv. A blank outcome means review is still in progress. This
preserves cases where Springcraft could not complete a check without
presuming the cause. Timings are incidental and vary across machines.

| Selection | Scope | Cases |
|---|---|---:|
| [Pilot](../pilot.ids) | Box pairs, rim fillets and lofts | 9 |
| [Expansion 1](round1/selection.ids) | All remaining cases from the first pilot's families | 111 |
| [Pilot 2](pilot2/selection.ids) | Nearly coincident boxes, scaled solids and separated solids | 9 |
| [Expansion 2](round2/selection.ids) | All remaining cases from the second pilot's families | 111 |
| [Pilot 3](pilot3/selection.ids) | Coaxial cylinders, sphere pairs and nearly touching spheres | 9 |
| [Expansion 3](round3/selection.ids) | All remaining cases from the third pilot's families | 111 |

Each pilot takes sorted IDs at zero-based positions 0, floor(n/2) and n−1
per family. The first pilot also has an independent replay. Expansions
exclude their pilots.

## Moved loft rejection

All 30 loft requests failed at the moved operand before the intersection.
See [the compiler diagnostic and public evidence](pilot/README.md#why-the-three-lofts-remain-open)
and [PartUp #20](https://github.com/pzfreo/partup/issues/20). Each rejected
program is saved under its case ID in [pilot](pilot/lofts) or
[expansion 1](round1/lofts). To reproduce one directly,

~~~sh
"$PARTUP" build results/round1/lofts/lofts-05d47bf6e2a44598.part -o target/loft.step
~~~

Both sketches specify the same normal and local X axis. Their origins
differ by a strictly positive multiple of that normal. For all 30 files
the absolute errors in the squared lengths from one and the dot products
from zero were at most 8.89e-16. Parallel distinct section planes therefore
satisfy the requirement cited in the rejection. This establishes a PartUp
issue independently of STEP measurement.

## Results for the first nine families

| Family | Pass at 1e-7 | PartUp issue | Under review |
|---|---:|---:|---:|
| Box pairs | 60 | 0 | 0 |
| Rim fillets | 30 | 0 | 0 |
| Lofts | 0 | 30 | 0 |
| Nearly coincident boxes | 38 | 0 | 2 |
| Scaled solids | 40 | 0 | 0 |
| Separated solids | 40 | 0 | 0 |
| Coaxial cylinders | 40 | 0 | 0 |
| Sphere pairs | 40 | 0 | 0 |
| Nearly touching spheres | 40 | 0 | 0 |
| Total | 328 | 30 | 2 |

No expressivity issue was established in these nine families. The other
4,857 cases were outside these selections.

### Two unresolved measurements

For [606d4cb2c19f1ee5](../suite/cases/near-coincident-boxes-606d4cb2c19f1ee5/reverse-difference.part)
and [e35f8199cf77a812](../suite/cases/near-coincident-boxes-e35f8199cf77a812/reverse-difference.part)
Springcraft failed B1 on the reverse difference. The [original report](round2/record.json)
records unavailable volume and area and two checker issues per case.
Reproduce with the round2 selection. Calls 0007 in zero-based cases 00012
and 00032 match the linked programs byte for byte. PartUp exported two
closed shells per file. Each declares a linear uncertainty of 1e-7 mm.
The translations are only a few billionths of a millimetre. Quiddity
returned no mass for at least one solid in each export. Establish whether
the exported boundaries are defective or the reader cannot resolve them
before attributing either failure. No empty result was substituted.

### Second opinion on the same box exports

The [paired measurements](round2/comparison.json) and
[OCCT report](round2/occt.json) retain both marks. The original Quiddity
report failed both cases at B1 on B minus A. OCCT 7.8.1 with adaptive
Gauss–Kronrod integration also failed both at B1, on A minus B. The two
readers disagree about which operation can be measured.

| ID suffix | Operation | Quiddity volume, mm³ | OCCT volume, mm³ |
|---|---|---:|---:|
| 606d4cb2c19f1ee5 | A minus B | 1.11557e-8 | unavailable |
| 606d4cb2c19f1ee5 | B minus A | unavailable | 2.83996e-9 |
| e35f8199cf77a812 | A minus B | 2.76029e-7 | unavailable |
| e35f8199cf77a812 | B minus A | unavailable | 7.26372e-8 |

The [initial adaptive Gauss control](round2/initial-gauss/comparison.json)
gave a pass for the first case and a failure for the second. It missed
the original analytic cylinder transverse inertia of 21π by about
1.25e-7 mm⁵. The current integration passes that control. For the second
box, even the current OCCT reverse difference has a negative inertia
diagonal, impossible for positive unit density. The helper refuses its
moments. No mark has been upgraded. Combining one direction from each
reader would conceal the disagreement.

## Fourth round and cumulative counts

[The fourth pilot](pilot4/README.md) and [its expansion](round4/selection.ids)
add 80 passes and three PartUp issues. Across all four rounds, 443 unique
IDs have been exercised. There are 408 passes, 33 PartUp issues and two
cases under review. The remaining 4,774 IDs have not been run. None has
been classified as an expressivity issue from missing source alone.
