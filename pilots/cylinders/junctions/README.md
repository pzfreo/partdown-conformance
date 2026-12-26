# Fillets on native cylinder junctions

Update 26 December 2026. [Main 1ce74656](../../main1ce7/README.md) passes
both requests and the other six crowned bars. The results below describe
the older builds, including tagged 0.2.7.

[PartUp #135](https://github.com/pzfreo/partup/issues/135) affects the
[two declined requests](declined.ids). The original judge reports
unsupported on fillet 3. There is no final STEP for either reader.

The [nine pilots](record.json) passed at 1e-7 and repeated byte for
byte for every PartUp source and STEP in their confirmation runs.
We kept all the original selectors and radii from 6fdd71ec4.
The [measurements](measurements.csv) cover 20 separate cylinder calls
and 56 suite programs. Two blank STEP fields denote the refusals.
Quiddity checked validity, volume and area on the 74 available solids.

| Family | Pilots | Total | Pass at 1e-7 | PartUp issue |
|---|---:|---:|---:|---:|
| Crown on a hub | 3 | 8 | 6 | 2 |
| Leaning cylinder foot | 3 | 6 | 6 | 0 |
| Plane and bore | 3 | 6 | 6 | 0 |

## Independent checks

For a radius R and half-width b define S(R,b) as the integral of
√(R² − y²) from −b to b. This gives b√(R² − b²) + R² asin(b/R).

* The [crowned bar](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/crowned_bar.rs#L434)
  has section 2bz + S(R,b) for arc centre height z. Add the round
  hub of radius r and height h, subtracting overlap h S(r,b).
  Hidden area is twice the overlap footprint plus the covered bar
  end, side strips and cylindrical arc. The family name mentions
  two calls but the [generated edits](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/crowned_bar.rs#L1081)
  require three. Preserve all three in order.
* A [leaning bore](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/slant.rs#L252)
  through thickness t removes a cylinder of effective length t/c
  for vertical axis component c. Each opening has area πr²/c.
  A post of length L starting at height z below the surface adds
  effective length L + z/c and one circular cap.
* The [keyed bore](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/curved.rs#L544)
  returns S(r,b) − 2bx to the drilled section for key start x.
  Replace an arc of length 2r asin(b/r) by two straight sides of
  length √(r² − b²) − x and an end of length 2b.

The [offline checks](../../../tests/results.rs) compare cylinder and
stock area and volume to these formulas. For completed sequences
they check both B15 marks, B14 mass values and the original result.

## Reproduction

With the [pinned binary](../../../results/main2e65.md#binary), build
[arch.part](arch.part) and [control.part](control.part) separately
using `partup build FILE`. Only the latter succeeds. Both hubs occupy
x² + y² ≤ 16 for 0 ≤ z ≤ 3. The side picks at x = 8 have wall
and crown normals with dot product 0.5. The faces meet at a nonzero
angle. The control changes only the cylinder construction. The
reduction omits the junction fillet and uses a longer bar. Neither
control substitutes for a scored program.

Run from the repository root with PARTUP set to the executable.

```bash
set -eu
cargo build --locked --release --bins
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" junctions junctions-{pilot,round}{43,76}
cargo run --locked --release --quiet --example tube_measure -- --edit "$r"/{pilot,round}{43,76} | cmp - pilots/cylinders/junctions/measurements.csv
cargo test --locked --release --test results native_junction_bases
cargo test --locked --release --test selectors
```
