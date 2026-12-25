The default Linux x86-64 CLI at `ec626ea0733bd74c05dd694f780d33728f906f50` rejects an extrusion-side and cut-wall edge pair. This is a cross-feature vertical edge, distinct from the pocket floor in #9.

Save this original fixture as `notch.part`.

```text
partdown 2
part "Open slot" {
  sketch plan on xy(0) { pad = rect(24,20) }
  slab = extrude(plan,6)
  sketch slot on xy(6) { opening = rect(8,10,center:[0,9]) }
  trim = cut(slot,depth:6)
  lips = fillet(edges(slab.sides, trim.walls, convex),1)
}
```

Run `partup build notch.part -o notch.step`. It exits 1 with `notch.part:7:33: expected cap`. Removing the lips line builds the sharp control.

Expected two convex vertical fillets where the slot opens through the slab side at (±4,10), each spanning 0 ≤ z ≤ 6. The reentrant edges at (±4,4) belong to the slot alone and remain sharp. The slot removes 8 × 6 mm² per section. Each lip removes 1 − π/4 mm² more, so the volume should be 6(24 × 20 − 8 × 6 − 2(1 − π/4)) = 2580 + 3π mm³.

Public Partdown 2 grammar evidence from [the estate model, lines 11–25](https://github.com/BadBagel47/fyriskaos/blob/b23d91dd8f547b05f35fd2cfd39bd23782bf7258/assets/cad/estate/core.part.txt#L11-L25) at commit `b23d91dd8f547b05f35fd2cfd39bd23782bf7258`, 2026-12-23 UTC, no detected root licence. Its extruded side and trimming cut supply the two named face sets. The fixture uses a finite slot to isolate the parser from outside cutting.
