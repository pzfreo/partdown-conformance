# Point classification on rounded cylinder ends and rounded profiles

**Retest** — [All ten cases passed](../../pilots/spindle/README.md) with the new Quiddity measurements. The original marks and independent controls follow.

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

## B15 on the original ten failed edits

The [direct replay](../../examples/fillet_points.rs) covers the four
rounded profiles and six cylinder ends. [Grouped results](fillet-points.json)
give the count and first zero-based index and point for each combination
of sample group, expected side and reader answers. The probe checks each
0002 export against the archived hash, the standalone edit.part and
the repeated exports with that hash. It verifies that each circular
corner or cylinder has an outer spindle surface with major radius R−F
and minor radius F. See both the [pilot](comparison.json) and
[expansion](../round37/comparison.json) for the original marks.

For the rounded profiles, let D be the distance in the xy plane to the
filled convex polygon whose vertices are the centres of the corner arcs.
D is zero inside and the minimum point-to-segment distance outside.
For the cylinders D is the distance to the axis. The sharp stock is
the region D ≤ R between the end planes. Above H−F the top round
reduces the section radius to R−F + sqrt(F²−(z−H+F)²). Thus the same
cylinder formula above applies with D in place of ρ. The
[section calculation](../../examples/support/fillet.rs) and Springcraft
agreed at all 81,920 samples. The smallest margin in the base-plane
and round tests exceeded 0.000020 mm.

For the input as sent, replay Springcraft's [global and near samples](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L1657-L1797)
with 4,096 points per group. This diagnostic continues after unknown
answers. It does not score the permitted limit alternative or change
the judge's allowance for misplaced points.

| Case suffix | Quiddity unknown | Quiddity wrong side | OCCT wrong side |
|---|---:|---:|---:|
| a2592faf1b3bca98 | 281 | 463 | 3 |
| 3c01a965877b59c4 | 4 | 0 | 597 |
| 8f278d41c78335d6 | 6 | 0 | 609 |
| fa613568de7ee3a1 | 7 | 0 | 640 |
| 422480fc7ec5d950 | 216 | 537 | 0 |
| 6988d1d73009ec2c | 181 | 374 | 1 |
| cd6248faba746ad2 | 244 | 417 | 4 |
| 6d7dd2370451c697 | 436 | 1354 | 165 |
| 746e5d5e4bbfa4a2 | 94 | 2204 | 140 |
| b88486fc29762cee | 407 | 1327 | 126 |
| Total | 1,876 | 6,676 | 2,285 |

Every Quiddity unknown or wrong side had the correct OCCT answer and
vice versa. Each case had at least one Quiddity unknown. Keep ten
primary failures and two passes and eight failures from the second
reader. The evidence supports a classification fault and does not
certify the entire exported solid.

Use the original pilot and expansion session directories, in that
order. With the OCCT helper built and the recordings retained, run

~~~sh
cargo run --release --locked --example fillet_points -- \
  target/cli025/p37/session-1/* target/cli025/exp37/session-1/* >target/fillet37.json
diff -u results/pilot37/fillet-points.json target/fillet37.json
~~~

To recreate missing recordings, use the repository's normal run command
with [pilot IDs](selection.ids) and [expansion IDs](../round37/selection.ids)
in their original order and use new recording directories. The probe
requires matching hashes for the PartUp 0.2.5 exports.
