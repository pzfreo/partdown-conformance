# Three-point symmetric quadratic control

The point-list syntax follows the two [public examples and provenance](../spline-path/issue.md).
A separate point list starts at the previous path endpoint. With two
additional points, equal chords and an interpolating polynomial of
degree at most two, these points determine the curve uniquely. The
public examples alone do not specify an interpolation law. The
controls test this narrow hypothesis on UpPart 0.2.0.

* In [Arch](parabola.part), y = 2 − x²/8. The area above y=0 is
  32/3. The rectangle below it contributes 24. Height 3 gives
  104 mm³. The exported B-spline has cubic control points
  (4,0), (8/3,4/3), (0,8/3), (−8/3,4/3), (−4,0)
  with one simple interior knot at half the parameter range.
  Degree elevation of the quadratic with controls (4,0), (0,4),
  (−4,0) followed by midpoint knot insertion gives exactly this list.
* In [Turn](turned.part), y = (x−3)²/2 below y=2 over [1,5].
  Section area 16/3 and centroid radius 3 give volume 32π by
  Pappus's theorem.

The pinned reader measured 104.00000000000001 and 100.53096491487342 mm³.
These diagnostics have no benchmark credit.

```sh
for name in parabola turned; do
    "$UPPART" build "diagnostics/quadratic-path/$name.part" -o "target/$name.step"
    original/target/release/examples/oval_mass "target/$name.step"
done
```
