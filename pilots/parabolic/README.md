# Symmetric parabolic segments in Partdown 2

[Asymmetric tips](tips/README.md) are now covered separately by a four-point translation.

The public [path guide](https://github.com/pzfreo/partup/blob/96a943ebb4fad09c5cc109e0fdea1924e3c3e8a9/docs/guide/partdown-2/reference/paths.md#L227)
(26 December 2026 UTC, accessed that day, Apache-2.0) documents
a three-sample parabolic arch. [Path steps](https://github.com/pzfreo/partup/blob/96a943ebb4fad09c5cc109e0fdea1924e3c3e8a9/docs/guide/partdown-2/reference/paths.md#L74)
use the current endpoint as the first sample.

For a polynomial quadratic with endpoints A,B and control P, use
A, (A+2P+B)/4 and B. Reflection symmetry about the perpendicular
bisector gives equal chord lengths. Limit this translation to distinct
axis-aligned chord endpoints with a reflected pair and weight exactly
one. This excludes the asymmetric paraboloid tips, hyperbolas and
periodic control splines.

The independent [control](control.part) has y=2x²/9, closed at y=2.
Integrating 2−2x²/9 from −3 to 3 gives area 8. Extruding by 5 gives
volume 40 and centroid (0,6/5,5/2). With the [2e65acf4 CLI](../../results/main2e65.md)
Quiddity 0.7.3 returned 40.00000000000001 and that centroid to rounding.
The exported cubic has a single simple interior knot halfway along
its domain and poles (−3,2), (−2,2/3), (0,−2/3), (2,2/3), (3,2)
to export precision. Degree elevation and insertion of that knot give
A, (2A+P)/3, (A+4P+B)/6, (P+2B)/3, B with P=(0,−2).
This checks the whole curve independently of the volume.

The [nine IDs](selection.ids) cover three conic profiles and three
each of the hole and rod junctions on a bowed wall. The conic sections
have area ∫(1−x²)dx = 4/3 over [−1,1]. The shifted section has first
moment 4 about the revolution axis. The wall reaches x=10.45 at y=5
with control x=10.9. Each requested Boolean and fillet stays in Partdown.

For fillet-rides-a-hole-rim-in-a-bowed-wall-5cc7c6d1062e999b the
untrimmed stock export also gives the predicted poles (10,0),
(10.3,5/3), (10.6,5), (10.3,25/3), (10,10) to rounding.
The normalized knot multiplicities are 4,1,4 at 0,1/2,1.
For the separate tangent-to-axis cases x=5y²/q², the midpoint
lies on the axis. Integrating (25−25y⁴/q⁴)/2 over [−q,q]
gives a volume of 20q per radian.

To repeat the pilot, set PARTUP to the pinned executable, build the
release binaries and use a fresh output directory.

~~~sh
cargo build --locked --release --bins
target/release/partdown-corpus run pilots/parabolic/selection.ids target/parabola-repeat \
  --cylinder --normals --closest --curvature --step-input --screw \
  --sweep --sweep-path --drawings --interference
~~~

## Confirmations on 26 December 2026 UTC

The [pilot record](record.json) is separate. All 21 IDs, including
the original nine, passed the unchanged 1e-7 checks in the confirmation
selections. Each linked directory holds its own selection and report.

| Family | Cases | First group | Remaining group |
|---|---:|---|---|
| Parabolic conic profiles | 6 | [2](../../results/pilot14/parabolic/) | [4](../../results/round14/parabolic/) |
| Bowed wall hole and rod fillets | 12 | [6](../../results/pilot123/parabolic/) | [6](../../results/round123/parabolic/) |
| Parabolic tangencies | 3 | [1](../../results/pilot127/parabolic/) | [2](../../results/round127/parabolic/) |

The [family comparison](families.csv) starts at local commit
32efee4caed006fb0d1935b3bef0b0162a34fb54. It joins the two
results/families.csv tables by family for the 146 rows with an original
B count above zero, excluding TOTAL. The increase in reviewed passes
equals the decrease in B for each family. The [live breakdown](../../results/evidence-families.md)
can change after this round.
