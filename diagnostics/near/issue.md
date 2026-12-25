The Linux x86-64 CLI at `ec626ea0733bd74c05dd694f780d33728f906f50` rejects a public Partdown 2 edge selector with default settings. Save this original fixture as `block.part`.

```text
partdown 2
part "Pad" {
  sketch plan on xy(0) {
    outline = rect(24,20)
  }
  solid = extrude(plan,6)
  finish = fillet(edges(near: [0, -10, 6]),1)
}
```

Run `uppart build block.part -o block.step`. Exit 1 with `block.part:7:29: expected ","` at the colon. Removing the finish line builds the sharp solid.

Expected the single upper edge at y = −10 to receive a 1 mm round. The given point lies exactly at the midpoint of that edge, away from every other edge. Each perpendicular section loses a unit square minus a quarter disk. Volume should be 24 × 20 × 6 − 24(1 − π/4) = 2856 + 6π mm³. This example needs no tie breaking or off-edge distance rule.

Public Partdown 2 evidence from jeffersonpikejr/deadfall at `74f2a2eda0c92a7e082ec7461ec5680c570da6f3`, 2026-12-22 UTC, MIT. The [worktop](https://github.com/jeffersonpikejr/deadfall/blob/74f2a2eda0c92a7e082ec7461ec5680c570da6f3/art/models/furniture/f_counter_top.part.txt#L7-L10) selects the midpoint of a straight extrusion edge. The [planter](https://github.com/jeffersonpikejr/deadfall/blob/74f2a2eda0c92a7e082ec7461ec5680c570da6f3/art/models/furniture/f_planter.part.txt#L7-L9) uses the same selector on a circular rim. This concerns the published `near:` spelling only.
