# Cylinder end treatments

The [nine pilots](record.json) cover the first, middle and last eligible
IDs for each ordinary finish and one case at each limiting radius.
All nine and the 26 confirmations passed at 1e-7 on
[PartUp 2e65acf4](../../../results/main2e65.md#binary) with Quiddity 0.7.3.

| Request | Confirmed | Pilots included |
|---|---:|---:|
| Chamfer one or both rims | 6 | 3 |
| Fillet one or both rims | 11 | 3 |
| Fillet the whole end or almost all of it | 9 | 3 |

Springcraft supplies cylinders on the default frame, at
[ordinary rims](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L4938)
and [limiting radii](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/rolling.rs#L818).
The edits, including every near point and size, are unchanged from
469dde81f. Only the stock now uses a direct tube. Each previous.csv
preserves the prior marks, including six earlier spindle retests.

## Independent check

Let r be the cylinder radius, h its height, s the edit size and q = r − s.
Each treated end replaces a band of height s. A chamfer is a frustum
with volume πs(r² + rq + q²)/3 and lateral area π√2 s(r + q).
For a fillet, measure z from the start of the band towards the end.
The radius is q + √(s² − z²). Integrating the disc areas from 0 to s
gives π(q²s + πqs²/2 + 2s³/3). Revolving the quarter arc gives lateral
area π(πqs + 2s²). At q = 0 these reduce to the hemisphere formulas.

Add a disc of area πq² for each finished end, an original disc for
each untouched end, and the intervening cylinder. For the near-limit
cases use the actual requested s, even at s = r(1 − 10⁻⁷).
The [52 measured exports](measurements.csv) have source and STEP hashes.
The offline check compares volume, area and transverse centroid with
absolute error below 1e-8. Springcraft applies its original judge separately.

## Reproduction

Set PARTUP to the pinned executable. Run from the repository root.

~~~bash
set -eu
cargo build --locked --release --bins
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" ends ends-{pilot,pilot11,pilot37,round1,round11,round37}
cargo run --locked --release --quiet --example tube_measure -- --rim \
  "$r"/{pilot,pilot11,pilot37,round1,round11,round37} | cmp - pilots/cylinders/ends/measurements.csv
cargo test --locked --release --test results cylinder_end_edits
cargo test --locked --release --test selectors
~~~
