# Ring intersections and B15

**Retest** — [Both finishes passed](../../pilots/membership/README.md) with trim checks on Quiddity measurements. The original reports follow.

On 26 December 2026 UTC the [probe](../../examples/ring_points.rs)
replayed the global and near-blend B15 samples on the recorded final
exports. Both are call 0004. The [chamfer](../round128/comparison.json)
and [fillet](comparison.json) comparisons pin the SHA-256 values.
Both original B1 and B14 checks passed. Quiddity 0.7.3 gave no batch
answer at B15. The secondary judge timed out measuring volume in
both cases. The direct point queries below bypass no judge checks
and assign no score.

| Finish | Global discrepancies | Near discrepancies | Unknowns included | OCCT disagreements on disputed points |
|---|---:|---:|---:|---:|
| [Chamfer](../round128/ring-points.csv) | 13 | 1,066 | 478 | 0 |
| [Fillet](ring-points.csv) | 21 | 1,618 | 768 | 0 |

Each batch has 4,096 samples. The [chain checks](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3451-L3483)
use the truth bounds for both groups. For the [near sample](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L1657-L1681)
the 65,536 candidate points include 31 whose membership changed for
the chamfer and 35 for the fillet. The CSV index is zero-based within
each batch. It lists every discrepancy before any judge excusals.
OCCT 7.8.1 queried only these disputed coordinates in blocks of 32,
with tolerance 1e-7 on the same files. Agreement here says nothing
about OCCT on the rest of the sample or on volume.

## Independent witnesses

[Springcraft's two tubes](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/pairs.rs#L1981-L2061)
have major radius 10 and tube radius 3. The union has a concave
joint. Both finishes fill material there. A point inside either
original tube must stay inside. Its distances to the centrelines are

* d₁ = hypot(hypot(x,y) − 10, z)
* d₂ = hypot(hypot(x − 16,z) − 10, y)

Global index 1255 is (8.190914932, 1.622712858, −0.605592585)
in both cases. The smaller distance is below 1.76 mm, more than
1.24 mm inside. Quiddity reported outside on both exports. OCCT and
Springcraft reported inside. Across the two tables, 618 outside
answers and 612 unknowns have at least 0.01 mm clearance inside one
tube. This independent subset demonstrates reader faults. The
[regression](../../tests/results.rs) keeps every other row as well.
Both cases remain open for primary replay.

## Reproduction

Build the [read-only helper](../../README.md#second-opinion-on-recorded-misses).
From the repository root set R128 and P130 to the original archived
run directories and run

~~~sh
export R128 P130
bash results/pilot130/ring-points.sh
cargo test --release --locked --test results ring_reader_disagreements
~~~
