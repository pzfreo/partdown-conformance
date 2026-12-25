UpPart CLI 0.2.0, 20a73caa3a9642e2a360c5671e3bf658e283296c, Linux x86-64, default options. This looks like a capacity boundary. Please support larger valid turn counts or document the bound and identify it in the diagnostic.

Save as long.part and run `uppart build long.part -o long.step`.

```text
partdown 2
part "Twisted guide" {
  frame spindle = place(origin:[0,0,0],z:[0,0,1],x:[1,0,0])
  sketch disk on xy(0) {
    region = circle(r:0.25,center:[1,0])
  }
  guide = sweep(disk,along:helix(pitch:1,turns:101,about:spindle))
}
```

The command exits 1 with `invalid helix pitch or turn count`. With 100 in place of 101 the build succeeds. With 128 the same generic error returns. This is separate from the older parser issue #5.

At parameter u in turns the transverse disk is the original disk rotated through 2πu and translated by u along Z. Distinct u lie at distinct heights. There is no self-overlap or singularity at 101. Each horizontal section has area π/16, so the expected volume is 101π/16 mm³ and the two cap centres are (1,0,0) and (1,0,101). This argument applies to any finite positive integer count.

Public Partdown 2 evidence for the additive helix syntax includes the [spring](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/fountain-pen/models/capless/spring.part.txt#L6-L7) at a29a621f4312fe811a10ee62d654877bd1e1c343, 24 December 2026 UTC, no detected root licence. It establishes the call form only. I found no public specification of an upper bound.
