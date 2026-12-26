# Starting solids for offsets and drafts

26 December 2026 UTC. Separate Partdown 2 stock diagnostics using
[PartUp ad2bf54](../../fix167/README.md) and Quiddity 0.7.3. No full
edit, replacement selector, refusal credit or Springcraft score follows
from these measurements.

The [selector](select.mjs) takes 290 pending draft and offset requests
from the current register. It excludes the held cases and removes the
[40 recorded cylinder stocks](../../cylinders/stock/README.md).
The [nine pilots](pilot.ids) are the first, middle and last eligible
IDs for closing drafts, closing offsets and L-prism offsets. Each
stock is a box or a straight extrusion. For profile area S, perimeter
P and depth H, volume is SH and surface area is 2S + PH. The first
nine matched both within 1.2e−13 and all eight face points matched
one trimmed face each before the [expansion](remaining.ids).

| Request | New stocks | Supplied face points |
|---|---:|---:|
| Draft | 64 | 104 |
| Offset selected faces | 68 | 169 |
| Offset whole solid | 98 | 0 |
| Offset twice | 20 | 0 |

[Springcraft's formulas](../../../upstream/protocol/src/model.rs#L767-L845)
supply the original analytical mass properties. The offline check repeats
the calculation from frozen input dimensions and [profile integrals](../../face-stock/mass.mjs).
For example, integrating πx² dy and 2πx ds along a turned meridian
gives its volume and area. These calculations only check measurements.

All 250 STEP exports had one geometrically valid solid and no unresolved
faces. The largest absolute residuals were 7.28e−12 mm³ and 9.10e−13 mm²
rounded up. The [two readers](occt.jsonl) agreed on all points on the same
STEP bytes. Both placed 266 on the boundary and seven deliberately above
the stock outside. The direct Quiddity surface parameter search returned
one trimmed face for 252 and **no face for 14** across 11 cases. Keep
these 14 lookup misses. They do not contradict the solid classifications
or identify a compiler fault.

All 14 are at angular seams in the original inputs. Dotting p minus
the frame origin with the three axes recovers local coordinates. Thirteen
have positive radial x and zero y on a turned line or circular arc.
For example, faces-past-closing-170e7bdd439011ed uses (6,0,5) and
(4+√2,0,8+√2). The other is (28,15,4) on a bore of radius 3 at (25,15)
in faces-past-closing-c88eae4df67e3c6d. These checks do not choose
another point, change tolerances or try an alternative face.

## Reproduction

Run `node pilots/offset/stocks/check.mjs` to verify the archive offline.
Each row stores the ID, Partdown hash, analytical volume and area,
STEP hash, validity, measured volume and area, and point observations.
Each observation records the original point, Quiddity state and matching
trimmed face indices with residuals in mm. SHA-256 identifies the original
STEP bytes. A fresh export can have a different timestamp.

With PARTUP pointing to the pinned executable, from the repository root

~~~bash
set -eu
d=pilots/offset/stocks
out=$(mktemp -d)
bash build-occt.sh
cargo build --locked --release --example offset_stock
reader=target/release/examples/offset_stock
"$reader" "$d/all.ids" > "$out/expected"
for batch in pilot remaining; do
  bash "$d/build.sh" "$batch" "$out/$batch"
  "$reader" "$d/$batch.ids" "$out/$batch" > "$out/$batch.jsonl"
  cat "$out/$batch.jsonl" >> "$out/measured"
  python3 "$d/second.py" "$out/$batch" "$out/$batch.jsonl" >> "$out/occt"
  cat "$out/$batch/sources.sha256" >> "$out/hashes"
done
node "$d/check.mjs" "$out/expected" "$out/measured" "$out/hashes" "$out/occt" > "$out/record.jsonl"
~~~
