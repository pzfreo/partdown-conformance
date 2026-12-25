# [Circular selection on summed end faces](https://github.com/pzfreo/partup/issues/74)

PartUp 0.2.3 Linux x86-64, a4ad44b6d6618b089539006d73cc3136ea0f8f26.

Use the original [sleeve.part](sleeve.part) and run `partup build sleeve.part -o sleeve.step`.

~~~text
partdown 2
part "Bushing" {
  sketch base on xy { rim = circle(r:8) - circle(r:3) }
  tube = extrude(base,12)
  bevel = chamfer(edges(tube.top + tube.bottom, circular),1)
}
~~~

The parser reports `5:57: expected "."`. The selector should pick the two outer rims and the two inner rims. Replacing it with `edges(near: [8,0,12]) + edges(near: [3,0,12]) + edges(near: [8,0,0]) + edges(near: [3,0,0])` builds and the STEP measures 2004.336112990289 mm³.

### Independent expectation

For a tube of outer radius R, inner radius r, height h and chamfer leg a, a section at distance z from either cap loses area 2π(R+r)(a−z) for 0 ≤ z ≤ a. Integrate at both ends. Volume is π[(R²−r²)h − 2(R+r)a²], or 638π mm³ in the control. Both cap annuli have radii 7 and 4.

### Published examples

[Partdown 2 selector](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/piasta.part.txt#L11) and [assembly parameters](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/main.asm.txt) by giovo90/ramie-robotyczne, d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2, accessed 2026-12-25. No licence found. Links only. Each published export has four conical surfaces at π/4, leg 0.7 mm. All three volumes check against the formula.

| Export | R, r, h (mm) | Published volume (mm³) |
|---|---|---|
| [38](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/step/38_wal_j1_30_20_l_145_mm.step) | 15, 10, 145 | 56864.397826302 |
| [39](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/step/39_wal_j2_30_20_l_112_mm.step) | 15, 10, 112 | 43905.328130244 |
| [40](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/step/40_wal_j3_20_12_l_132_mm.step) | 10, 6, 132 | 26490.914564718 |

This supports the circular filter on a sum of end faces. Mixed curved and straight boundaries need separate evidence.
