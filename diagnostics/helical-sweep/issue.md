The default Linux x86-64 CLI at `ec626ea0733bd74c05dd694f780d33728f906f50` rejects the helix expression in a Partdown 2 additive sweep. This is a parser coverage issue. A public [spring](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/fountain-pen/models/capless/spring.part.txt#L6-L7) and [thread ridge](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/fountain-pen/models/piston-1929/rod.part.txt#L15-L16) use the same call form. Both are at commit a29a621f4312fe811a10ee62d654877bd1e1c343 dated 2026-12-24 UTC, with no detected repository root licence.

Save this original fixture as `coil.part`.

```text
partdown 2
part "Two turn coil" {
  sketch thread on xz {
    ridge = circle(d:1,center:[0,4])
  }
  coil = sweep(thread,along:helix(pitch:3,turns:2,about:x))
}
```

Run `uppart build coil.part -o coil.step` with experimental features off. The result is `coil.part:6:29: expected "["` at the helix expression.

The parser should accept a helical path here. For positive right-handed screw motion, the centre of the swept disk at angle t is (3t/(2π), −4 sin t, 4 cos t) for 0 ≤ t ≤ 4π. It starts at (0,0,4) and ends at (6,0,4). Consecutive turns are separated by 3 mm, three wire diameters. With a rigid radial section, the swept volume is 4π times the first radial moment of the disk, or 4π² mm³. The parse failure occurs before any choice of section transport. Please verify transport independently before using the conditional volume as a regression assertion.
