# Inner foot point classification · 26 December 2026

Two Partdown 2 turned rims failed Springcraft B15 with an ambiguous point.
The original OCCT run timed out on volume. A separate classification query
on the exact final STEP bytes now isolates a Quiddity measurement fault.
Both marks remain failures. This diagnostic makes no claim about volume or
other untested clauses.

| Final export | Springcraft ID | Native Quiddity Out | Native Quiddity Unknown | OCCT In |
|---|---|---:|---:|---:|
| [10](10.json) | fillet-turned-spline-rim-4411e272ef6bba07 | 2 | 3 | 5 |
| [11](11.json) | fillet-turned-spline-rim-4a2e4f5b94bc0ef4 | 2 | 1 | 3 |

Native Quiddity 0.7.3 agreed on all 4,096 global samples per case.
All eight discrepancies came from the 4,096 near samples per case.
[Quiddity 0.7.4](https://crates.io/crates/quiddity/0.7.4) reproduced the
same four Out and four Unknown results when queried on these eight alone.
OCCT 7.8.1 returned In for each at the original 1e-7 tolerance.
The files give zero-based indices, full coordinates and STEP SHA-256.

## Independent check

In the radial section let (r,z) be the input uniform cubic spline.
For the concave inner foot the centre of the rolling circle lies along
the outward normal (z',−r') divided by the tangent speed, at distance
0.5 mm from the spline. Tangency to the plate fixes its height at
4.1936411946081815 + 0.5 mm. Solving on span 4 gives centre radius
4.10634898463354 mm and contact height 4.88699725996465 mm. The STEP
tori in both files give radius 4.1063489846335415 and tube radius 0.5.

Each disputed point lies between plate and contact heights with radial
coordinate between the centre radius and 8 mm. Here material extends
outwards from the right branch of the inner arc toward the middle of
the annulus. All eight distances from the circle centre exceed 0.5 mm
by 0.003649101 to 0.031442053 mm. For example, sample 871 in export 10
is 0.026767046 mm beyond the circle on the material side. Both Quiddity
versions returned Unknown. Run the offline check from the root with
`node pilots/fix160/points/verify.mjs`.

## Reproduce from the unchanged local recording

Use the existing OCCT helper and a separate Cargo target for 0.7.4.
No compiler invocation, STEP editing or change to the scored worker is needed.

~~~bash
set -eu
d=pilots/fix160/points
tmp=$(mktemp -d)
gzip -dc pilots/fix160/occt-comparison.json.gz > "$tmp/index.json"
cargo build --release --locked --example ring_points --target-dir "$tmp/base"
cargo build --locked --manifest-path "$d/reader/Cargo.toml" --target-dir "$tmp/new"
for i in 10 11; do
  tar --zstd -xOf /tmp/fix160-remaining.tar.zst \
    "./session-3/1256289-1798313067898016816/000$i/0006/output.step" > "$tmp/$i.step"
  "$tmp/base/release/examples/ring_points" "$tmp/index.json" "$tmp/$i.step" > "$tmp/$i.json"
  node "$d/compare.mjs" "$tmp/$i.json" "$tmp/$i.step" "$tmp/new/debug/rim-reader" > "$tmp/$i.result"
  cmp "$d/$i.json" "$tmp/$i.result"
done
~~~
