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
  "$PARTUP" build "diagnostics/helical-ports/$part.part" -o "$dir/$part.step"
  original/target/release/examples/oval_mass "$dir/$part.step" | tail -1
done
~~~

## Relieving the cut with a second sweep

[scallop.part](scallop.part) removes a swept half ellipse from the slot.
In each transverse plane this subtracts π(0.6)(0.5)/2. The removed
portion lies within the rotor. [raised.part](raised.part) therefore
retains four such half ellipses along the inner walls. For the opposite
hand in [left.part](left.part), start below XY and reflect both the
sweep and its cut before removing the negative half.

Use the same commands above with scallop, raised and left. Run
`python3 diagnostics/helical-ports/check.py` for the independent volume
and area integrals. The changed wall is parameterized by the half
ellipse rotated through kz. Composite Simpson quadrature at 4,096
and 8,192 panels agrees to 1e-11 for its added area per unit height.

| Program | Expected volume | Measured volume | Expected area | Measured area |
| --- | ---: | ---: | ---: | ---: |
| scallop.part | 22.586283305884592 | 22.58628330588952 | 70.03020356114762 | 70.03020356113736 |
| raised.part | 273.6163457440581 | 273.6163457440145 | 415.9038319873382 | 415.90383198730706 |
| left.part | 22.586283305884592 | 22.586283305889438 | 70.03020356114762 | 70.03020356113707 |
