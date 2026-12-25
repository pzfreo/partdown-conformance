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
