# Helical transport of a transverse section

[Helical sweep and cut sources](../../evidence/discovery/helical-motion.md)
establish the call forms. [Node reflection](https://github.com/makesgamessteve-hash/fukuruma/blob/efa033feb4ac78a6abd2fe620bc20836355c043b/tools/models/harbour/cage_armour.part.txt#L21-L23)
at efa033feb4ac78a6abd2fe620bc20836355c043b, 23 December 2026 UTC, MIT,
reflects a solid feature across XY. The examples below are independent
tests of the extension of screw motion to a transverse disk. They do
not infer a general moving-frame rule for curved paths.

A section S normal to Z is transported by the right-handed screw
(R_z(t), Pt/(2π)). At height z there is a single copy of S turned
by 2πz/P. Rotation preserves area, and distinct section heights
cannot intersect. With radius ½ and axial travel h the swept volume
is hπ/4, whatever the offset or number of turns. For negative twist
angle −T over height h starting at z₀, start the positive sweep
below XY at −z₀−h, with the section pre-rotated by −T. Mirror in XY
and remove the negative half. At height z₀+s the phase becomes
−T + (h−s)T/h = −sT/h.

| Original program | Expected volume (mm³) | UpPart 0.2.0 and pinned reader |
|---|---:|---:|
| [Two turns](spiralXY.part) | 2π | 6.283185307157731 |
| [Two-turn cut](socket.part) | 8000 − 2π | 7993.7168146928425 |
| [48-turn cut](dense.part) | 8000 − 3π/2 | 7995.287611019634 |
| [Two turns followed by ¼](double.part) | 8000 − 9π/4 | 7992.931416529445 |
| [Mirror then trim](mirrored.part) | 2π | 6.283185307157711 |

The [101-turn diagnostic](issue.md) is [UpPart #57](https://github.com/pzfreo/uppart/issues/57).
These are independent controls outside the benchmark.

```sh
folder=$(mktemp -d)
for name in spiralXY socket dense double mirrored; do
    "$UPPART" build "diagnostics/transverse-helix/$name.part" -o "$folder/$name.step"
done
original/target/release/examples/oval_mass "$folder"/*.step | grep 'step mass'
```
