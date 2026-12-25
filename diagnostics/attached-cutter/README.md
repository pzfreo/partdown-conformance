# Rigid placement by an imported cutter

Partdown 2 [use and cut with explicit origin](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/a292d275be81e9630649d639d7385da89f8040e5/yayinlar/2026-12-22-p26-igne-valf/kaynak/valve_body.part.txt#L67-L71),
TurkisiEngineering/turkisi-cad-hub at a292d275be81e9630649d639d7385da89f8040e5,
2026-12-24 UTC, no detected root licence. The imported cutter is a
sibling Partdown source. The side port uses the inverse attachment
frame to place the cutter mouth at the stock. See also the
[helical motion](../../evidence/discovery/helical-motion.md) and
[parallel loft](../placed-loft/issue.md) evidence.

These five original controls all use rigid motion Rx + b with
b = (1,2,3), R having columns (0.8,0,−0.6), (0,1,0), (0.6,0,0.8).
Express the stock frame in cutter coordinates with columns of Rᵀ
and origin −Rᵀb = (1,−2,−3). Place a void in a larger cutter C.
Cutting the resulting C ∖ V from stock S contained in the moved C
gives S ∩ (RV + b). This moves the actual B-rep inside Partdown.
No STEP transform, prebuilt file or judge change is involved.

| Entry and tool | Independent calculation in mm³ | Measured on 0.2.0 |
|---|---|---:|
| [moved](moved.part) and [groove](groove.part) | 4π radians × radius 4 × disk area π/4 = 4π² | 39.478417604289 |
| [keep](keep.part) and [cavity](cavity.part) | 5π radians × radius 4 × unit square area = 20π | 62.831853071796 |
| [loft](loft.part) and [bore](bore.part) | Frustum restricted to 0 ≤ z ≤ 8 with radii 5.7 and 3.3, volume 8π(5.7² + 5.7 × 3.3 + 3.3²)/3 | 521.001725671332 |
| [pin](pin.part) and [stadium](stadium.part) | Stadium with base area 24 + 4π, scale 1 to ½ over height 8, volume (24 + 4π) × 8 × 7/12 | 170.643062867010 |
| [cone](cone.part) and [oblique](oblique.part) | Ellipse with semiaxes 4 and 2, same scale and height, centre drifts by (2,1). Translating slices preserves volume 8π × 8 × 7/12 | 117.286125734019 |

The helical volumes integrate radius over the radial section times
angle. The pitch exceeds section height. Each retaining cylinder
covers its whole void within the intended axial extent.

Keep the sibling sources together. From the repository root:

```sh
folder=$(mktemp -d)
for name in moved keep loft pin cone; do
    "$PARTUP" build "diagnostics/attached-cutter/$name.part" -o "$folder/$name.step"
done
cargo run --offline --locked --quiet --release --manifest-path original/Cargo.toml \
  --features observed --example oval_mass -- "$folder"/*.step | grep 'step mass'
```
