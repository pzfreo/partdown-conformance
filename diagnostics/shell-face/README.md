# Partdown 2 shell rejects a face selected by proximity

On [UpPart 0.2.1](../release021/README.md) build
e1b0e31f2ad1c3b05797d3ef97fbb335d80e62bc, save this original example
as side.part and run `"$UPPART" build side.part -o side.step` with a fresh output path.

```
partdown 2
part "Open housing" {
  sketch plan on xy(0) {
    basePlan = rect(6,4,center:[0,0])
  }
  base = extrude(plan,5)
  box = shell(open:base.near([-3,0,2]),wall:1)
}
```

Observed at 7:29, `expected ","` at the opening parenthesis of near.
The point is strictly inside the x = −3 face. This face alone has
distance zero. The open side leaves a 5 × 2 × 3 void. Expected
volume is 120 − 30 = 90 mm³. Changing only the selector to
`base.left` builds and yields 90.00000000000001 mm³.
As a second control, opening `base.bottom + base.left` leaves a
5 × 2 × 4 void and yields 80.00000000000001 mm³.

Public Partdown 2 language evidence, both with no detected root licence

* [Shell by proximity](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/spinner/models/parts/e_shroud.part.txt#L11), 24 December 2026 UTC.
* [Two openings](https://github.com/louzhang15/Turret/blob/d1bf3b94b84645d7ae13fcfdd3b920af57571f76/Bubble-machine/source/duct_cover.part#L15), 22 December 2026 UTC.

## Directional names on a tilted block

The [right selector](https://github.com/julydeath/esl-shelf-labels/blob/20fbd28285e36e9f233a22f045ce07efb6f9a664/hardware/label-case-3d/source/control_box.part.txt)
appears on a sketch support in Partdown 2, 23 December 2026 UTC,
no detected root licence. Together with the two-opening source above
this motivates testing adjacent named faces.

[Horizontal](right-xy.part) gives 80 mm³, as for the left and bottom
control. [Inclined](right-tilt.part) reports a missing shell opening.
Keeping the sketch X axis parallel to world X and tilting about X
with normal (0,0.6,0.8) gives 80.00000000000006 mm³. The evidence
does not settle whether right is a world or local direction.
Classify this as insufficient language evidence. A point selector
would remove the ambiguity once #64 is resolved.
