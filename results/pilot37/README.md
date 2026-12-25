# Point classification near a fully rounded cylinder end

## Reproduction for reader maintainers

With PartUp 0.2.5, Quiddity 0.7.3 and OCCT 7.8.1, both readers
misclassify points away from the boundary on the same STEP export.
This isolated control does not change a Springcraft result. It explains
why selecting the more favourable reader would be unsafe.

Build the [optional measurement helper](../../build-occt.sh) and use a
fresh directory from the repository root. The example reads the existing
export. It writes no geometry.

~~~sh
id=fillet-rim-takes-the-whole-end-6d7dd2370451c697
work=$(mktemp -d)
"$PARTUP" build "suite/cases/$id/edit.part" -o "$work/output.step"
cargo run --release --locked --example classification_probe -- \
  results/round37/record.json "$id" "$work/output.step"
~~~

This [standalone input](../../suite/cases/fillet-rim-takes-the-whole-end-6d7dd2370451c697/edit.part)
extrudes a circle of radius R = 4.431418427283135 mm to H = 11.045789756688157
mm, then rounds its upper edge by F = 4.4309752854404065 mm.
The measured STEP contains a cylinder of radius R up to z = H−F,
an outer degenerate toroidal surface with major radius R−F and minor
radius F at that height, and planar caps at zero and H.
The toroidal patch runs from the cylinder to the top disk.
See the [paired readings](../round37/probes/fillet-rim-takes-the-whole-end-6d7dd2370451c697.json).

* At (0.2047048392480122, 0.0847915206999309, 4.97060539050967)
  the radius is 0.05 R and z is below H−F = 6.61481447124775.
  This point lies inside the cylindrical portion. Quiddity returns Out,
  with crossing counts 2, 2, 2, 1, 1, 1, 2. OCCT returns In.
* At (2.2517532317281344, 0.93270672769924, 10.493500268853749)
  the radius is 0.55 R. The boundary at this height has radius
  R−F + √(F²−(z−H+F)²), smaller than 0.55 R. OCCT returns In.
  Quiddity returns Out.

## Scope

For each of the six failed cylinder IDs the [control](../../examples/classification_probe.rs)
samples eight azimuths and checks distance in the radial section. For
0 < z < H, a point of radius ρ is inside precisely when

    max(0, ρ−R+F)² + max(0, z−H+F)² < F².

The separate diagnostic grid omits probes within 0.01 mm of the curved
or cylindrical surface. The original judge's sampling, boundaries and
tolerances remain unchanged. The saved examples include each reader's
first discrepancy, Quiddity ray counts and the SHA-256 of call 0002.
The offline tests check both examples per file using the section radius
and tie the hash to the secondary report.

| Selection | Probes | Quiddity wrong side | Quiddity unknown | OCCT wrong side |
|---|---:|---:|---:|---:|
| [Pilot](probes) | 10,216 | 0 | 9 | 320 |
| [Expansion](../round37/probes) | 10,208 | 2,987 | 718 | 23 |

The raw B15 failures remain open. These diagnostic points were chosen
independently of the judge's points, so the control alone cannot identify
the cause of every judge discrepancy. The corner-radius cases use
different shapes and are outside this control.
