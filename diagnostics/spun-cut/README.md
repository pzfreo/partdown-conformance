# Repeated circular features

[PartUp #59](https://github.com/pzfreo/partup/issues/59) · [Original example and public syntax evidence](issue.md)

The additive control [crown.part](crown.part) has four identical
elliptical segments. Its base area by the shoelace formula is
53.46661168379036 mm². Each side uses an ellipse with semiaxes
5 and 2. In sketch coordinates the window retains the lower arc
from x = −3 to 1, with central parameter interval
t = asin(3/5) + asin(1/5). In world coordinates the endpoints are
(3.6,−3) and (2 + 2√0.96,1). The window behind their chord is
inside the octagon. The area added beyond it is the corresponding
unit-circle segment multiplied by the determinant 10, or
5(t − sin t). The remaining copies are rigid quarter turns.
At 3 mm height the total is 166.21872453031023 mm³.
The pinned reader measured 166.21872453031028 mm³.

Run from the repository root with the [0.2.0 wheel](../v020/README.md).

```sh
for name in crown four plate; do
    "$PARTUP" build "diagnostics/spun-cut/$name.part" -o "target/$name.step" &&
        original/target/release/examples/oval_mass "target/$name.step"
done
```

Only plate is expected to hit the reported defect. These are
independent controls with no Springcraft credit.
