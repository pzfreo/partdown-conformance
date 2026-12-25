# A circular disk segment under unequal axis scaling

[Original control](arc.part) using the same Partdown 2 region
[examples and provenance](../ellipse-window/issue.md) as the window probe.
The plane x=1 cuts the ellipse at normalised abscissa −0.6. The retained
unit-disk segment has area acos(0.6) − 0.6 × 0.8 by subtracting the
isosceles triangle from its sector. Multiply by the semiaxis product
0.9375 × 1.25, add the rectangle area 6 and extrude by 5. Expected
volume 32.6208704179782 mm³ agrees with the pinned reader on PartUp
0.2.0. This is a control only.

```sh
"$PARTUP" build diagnostics/elliptic-shoulder/arc.part -o target/arc.step
original/target/release/examples/oval_mass target/arc.step
```
