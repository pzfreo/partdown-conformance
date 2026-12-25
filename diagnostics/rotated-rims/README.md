# [PartUp #76](https://github.com/pzfreo/partup/issues/76)

PartUp 0.2.3 at a4ad44b6d6618b089539006d73cc3136ea0f8f26, Linux x86-64. Use the original [recess.part](recess.part) and run `partup build recess.part -o recess.step`.

~~~text
partdown 2
part "Recess" {
  sketch base on xy(0) { profile = ellipse(8,6,center:[0,0]) }
  body = extrude(base,3)
  sketch upper on place(origin:[0,0,4],z:[0,0,1],x:[0.9999999999995,0.0000009999999999998333,0]) {
    inset = ellipse(8,6,center:[0,0])
  }
  lip = cut(upper,depth:3)
}
~~~

The ellipse centred at the origin has semiaxes 4 and 3 mm. The tool rotates the same ellipse by θ radians and cuts down to z = 1. All four planar crossings are transverse at nonzero θ in this range. Each of the two remaining lobes above z = 1 joins the intact base over positive area. This is a connected solid.

| θ | X direction in the second sketch | Expected volume mm³ | Result |
|---|---|---:|---|
| 0.000001 | As above | 37.69912584307752 | Three faces fail to pair off at (4,0,2) |
| 0.00001 | [0.99999999995,0.000009999999999833334,0] | 37.69925184307751 | Cannot classify face piece |
| 0.0001 | [0.999999995,0.00009999999983333334,0] | 37.70051184307479 | Reports coincident faces |
| 0.001 | [0.9999995000000417,0.0009999998333333417,0] | 37.71311184034720 | Builds, measured 37.7131118403472 |

### Derivation

Write D = diag(4,3) and R for rotation by θ. Scaling by D⁻¹ turns the original ellipse into a unit disk. The other ellipse is the image of the disk under T = D⁻¹ R D. Its singular values are s and 1/s with s ≥ 1. From trace(TᵀT) − 2 we get s − 1/s = 7 sin(θ)/12.

In principal axes the ellipse crosses the disk at angle atan(1/s) in the first quadrant. Integrating half the difference of squared radial distances between that angle and π/2 gives area atan(s) − π/4 inside the disk but outside the ellipse in one quadrant. Multiply by four, restore the area factor 12, and multiply by the 2 mm height of the cut region. Add the intact bottom 12π. Total volume is 12π + 48 atan(7 sin(θ)/24) mm³.

Please keep both lobes and the original plane heights. A nominally coincident cut gives only 12π and misses positive volume.

## Release check on 2026-12-25

PartUp 0.2.4 at [the pinned wheel](../release024/README.md) still
reported the three-face failure at 0.000001 and a classification
failure at 0.00001. The [issue correction](https://github.com/pzfreo/partup/issues/76#issuecomment-8075000140)
distinguishes the four intersections from the two retained lobes.
Each retained lobe contributes two quadrant pieces. The formula is
unchanged. The issue closed after this binary was produced. Check
again when a subsequent release is available.
