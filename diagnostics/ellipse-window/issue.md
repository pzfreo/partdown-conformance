Linux x86-64 PartUp CLI 0.2.0, 20a73caa3a9642e2a360c5671e3bf658e283296c, default options. Original Partdown 2 reproduction. This concerns intersection with a four-line rectangular region, separate from the subtraction failure reported separately.

Save as `polygon.part` and run `partup build polygon.part -o polygon.step`.

```text
partdown 2
part "Segment" {
  sketch blank on xy(0) {
    oval = ellipse(10,6,center:[0,0])
    window = polygon([[0,-4],[6,-4],[6,4],[0,4]])
    cap = oval & window
  }
  block = extrude(blank,4)
}
```

Observed twice with fresh output paths, exit 1 with `expected ellipse or axis-aligned rectangle`.

Replace only the polygon expression with `rect(6,8,center:[3,0])`. This builds. Both windows describe exactly [0,6] × [−4,4], including the same transverse crossings at (0,±3). Both should retain the right half of an ellipse with semiaxes 5 and 3. Expected one solid of volume 4 × 5 × 3 × π/2 = 30π mm³. Quiddity 0.7.3 measures 94.2477796076938 mm³ in the rect control. Removing the oval and cap assignments from the original also builds and gives the full window volume 192 mm³.

Public Partdown 2 component evidence includes a [polygon](https://github.com/makesgamessteve-hash/fukuruma/blob/efa033feb4ac78a6abd2fe620bc20836355c043b/tools/models/walker/hull.part.txt#L8-L14) at efa033feb4ac78a6abd2fe620bc20836355c043b, 2026-12-23 UTC, MIT, and [ellipse region operations](https://github.com/starbucks005-alt/etl-lab/blob/ded4b3b256f0c9aa8d3e42b1b83c536eac3c0391/al-panel/3D_printer_files/scripts/copper_v1/ear_trim.part.txt#L23-L29) at ded4b3b256f0c9aa8d3e42b1b83c536eac3c0391, 2026-12-24 UTC, no detected root licence. The equivalence follows directly from the coordinates.
