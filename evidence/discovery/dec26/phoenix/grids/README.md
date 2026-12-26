# Partdown 2 surface grids and cuts

NIRVANA mechanical phoenix by Houraiji9 and contributors. Revision
[467b8b9ab4af63ef9c360819c3a9cdc2702caea6](https://github.com/Houraiji9/nirvana-phoenix/tree/467b8b9ab4af63ef9c360819c3a9cdc2702caea6),
2026-12-23. [CERN-OHL-P-2.0](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/LICENSING.md) covers the Partdown
sources and STEP files. Accessed 2026-12-26 UTC. See the [part map](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/validation/inputs/parts.json)
and [PartUp #115](https://github.com/pzfreo/partup/issues/115#issuecomment-8093392771).

The [manifest](files.tsv) pins all 210 native part sources plus three
STEP exports. All 210 headers are Partdown 2. A lexical scan after
stripping line comments found 226 spline calls, four sew calls and
21 cut calls starting with a sew argument. The scan found no offset call
or explicit knot, control, weight, periodic, bspline or nurbs argument or
call. This search can miss other spellings. The grid syntax here supplies
samples and no tolerance or STEP file. It leaves Springcraft's [loose
face sewing](../../../../../upstream/doc/api.md#sew), periodic profile
control points and whole-solid offsets open.

| Source | Published support | Grid | Role |
|---|---|---:|---|
| [Skull L13](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/hd_01.part.txt#L13) | [HD-01](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-HD-01_Skull.step) #1526 | 9 × 29 | exterior |
| [Helper L7](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/hd_01_t1.part.txt#L7) | HD-01 #1951 | 6 × 29 | [imported cut L30](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/hd_01.part.txt#L30) |
| [Upper beak L7–8](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/hd_02.part.txt#L7-L8) | [HD-02](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-HD-02_Upper_beak.step) #738 and #433 | 8 × 29 and 9 × 29 | exterior and cut |
| [Lower beak L7–8](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/source/3d-builds/hd_03.part.txt#L7-L8) | [HD-03](https://github.com/Houraiji9/nirvana-phoenix/blob/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/cad/parts/NV-HD-03_Lower_beak.step) #598 and #357 | 6 × 29 and 9 × 29 | exterior and cut |

## What the measurements establish

The two beak cutters reuse the skull grid. Six observations therefore
cover four distinct inputs. Every row repeats its first point at the end.
The STEP surfaces are bicubic with clamped endpoint multiplicities of four,
simple interiors, and two more poles than sample positions along each axis.
The recorded V closure flag is true.

1. For an interval along either axis, sum the square roots of the Euclidean
   chord lengths over the parallel lines. Include the duplicated seam
   column in the U calculation. Normalize the cumulative sums only after
   pooling. The resulting knot arrays agree to 1.2e-16. Uniform and ordinary
   chord spacing each miss by over 0.01 on every grid.
2. Evaluate the tensor product by Cox–de Boor recursion at every knot pair.
   All supplied samples lie on the untrimmed supports within 1.5e-14 mm.
   Trimming can remove some of those points from the final boundary.
3. On every row of poles, differentiate the V spline twice, checking
   opposite ends at orders zero through two. The maximum discrepancy is
   1.2e-11 or less in normalized parameters. The seam is consistent with
   periodic C² interpolation.
4. Differentiate every U column three times. The piecewise constant
   derivatives agree across the first and last interior breaks within
   5.4e-11. Other interior jumps exceed one. These are the cubic
   not-a-knot end conditions.
5. In HD-03, face #1296 caps the positive end at Y=49.5 and #1301
   faces toward negative Y at the tool end Y=32. The cutter has reversed
   sense. These observations do not settle nonplanar closures or open grids.

[Results](measurements.txt) give five search counts then export suffix,
entity, source stem, line, rows, columns, face senses, three maximum
knot errors (uniform, square root, chord), maximum interpolation distance
in mm, seam errors at orders 0–2 and maximum end jump. [Original diagnostic
programs](../../../../../pilots/v027/sew-grids/README.md) are separate.

## Additional public screen

A GitHub README search for Partdown and Claude 3D Builds with activity
since 2026-12-26 yielded three additional designs outside the earlier
snapshot table. All checked on 2026-12-26 UTC at commits dated that day.
The part calls were screened in memory for offsets and explicit profile
controls. No STEP geometry was inferred from these three sources.

| Source tree | Licence | Observation |
|---|---|---|
| [sarns/servo-drehteller](https://github.com/sarns/servo-drehteller/tree/39bf3a7ac321ad7fe35d8a6ed2973256b97bb36a/cad/partdown) | No licence found, read only | 25 Partdown 2 parts, no offset or explicit control-knot form |
| [zertechleba](https://github.com/zertechleba/drzak-toaletniho-papiru-1541/tree/a4529f6eba1307870f7419d2eb82f68f02ef068d/zdroj) | [CC BY 4.0](https://github.com/zertechleba/drzak-toaletniho-papiru-1541/blob/a4529f6eba1307870f7419d2eb82f68f02ef068d/LICENSE) | Nine Partdown 2 parts, no offset or explicit control-knot form |
| [dl9msr](https://github.com/dl9msr/dl9msr-shack-schild/blob/8e6b07d22149857ba2e43015416f125a3c290787/quelle/lettering.part.txt#L23-L24) | [CC BY-SA 4.0](https://github.com/dl9msr/dl9msr-shack-schild/blob/8e6b07d22149857ba2e43015416f125a3c290787/LICENSE) | Three Partdown 3 parts, two offsets of planar lettering |

## Recheck NIRVANA

Run with Node 24 in this directory. The checker verifies the blob IDs
before reading any geometry. No compiler or judge is invoked.

~~~sh
set -eu
dest=$(mktemp -d)
while read -r path hash size; do
  curl -fsSL "https://raw.githubusercontent.com/Houraiji9/nirvana-phoenix/467b8b9ab4af63ef9c360819c3a9cdc2702caea6/$path" -o "$dest/${path##*/}"
done < files.tsv
node check.mjs "$dest" > "$dest/observed.txt"
diff -u measurements.txt "$dest/observed.txt"
~~~
