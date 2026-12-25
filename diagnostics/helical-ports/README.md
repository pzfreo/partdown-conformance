# Spinning a helical slot cutter

Original unscored controls for the [0.2.2 wheel](../release022/README.md).
The [imported cut](../spun-import/issue.md) and
[helical transport](../transverse-helix/README.md) controls establish
the component forms. This checks their composition independently.

Each horizontal slice has the same area. At height zero the rectangle
covers 3 ≤ x ≤ 7 and |y| ≤ 1. It removes the integral of
√(36 − y²) − 3 over −1 ≤ y ≤ 1 from the disk of radius 6.
The four quarter-turn copies are disjoint. They rotate together by π/4
over the 3 mm height. For n copies, let

    d = asin(1/6)
    A = 36π − n (√35 + 36d − 6)
    k = π/12
    F(x) = (x √(1 + k²x²) + asinh(kx)/k)/2

Volume is 3A. The cylinder loses 12d of perimeter per opening.
Each straight wall sweeps with area element √(1 + k²s²) ds dz
where s is the distance along the edge from its supporting line's
nearest point to the axis. This follows by crossing the edge tangent
with the screw velocity (−ky,kx,1). Hence total area is

    2A + 3 (12π + n (2F(1) + 2F(√35) − 2F(3) − 12d)).

| Program | Expected volume | Measured volume | Expected area | Measured area |
| --- | ---: | ---: | ---: | ---: |
| one.part | 321.4593746826724 | 321.4593746826721 | 354.4532209598264 | 354.45322095982215 |
| rotor.part | 267.96147896759646 | 267.9614789675962 | 399.9368640762127 | 399.93686407619595 |

Run from the repository root with the release reader built.

~~~sh
dir=$(mktemp -d)
for part in slot one rotor; do
  "$UPPART" build "diagnostics/helical-ports/$part.part" -o "$dir/$part.step"
  original/target/release/examples/oval_mass "$dir/$part.step" | tail -1
done
~~~
