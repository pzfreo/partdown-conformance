The Linux x86-64 CLI at `c310fa9ab6861a49434c8ad2daddef67e5749b8e` now builds the single ellipse from #6. The published sketch subtraction form still fails. Save this original example as `washer.part`.

```text
partdown 2
part "Oval washer" {
  sketch plan on xy(0) {
    band = ellipse(14,10) - ellipse(10,6)
  }
  washer = extrude(plan,2)
}
```

Run `partup build washer.part -o washer.step` with default settings. It exits 1 with `ellipse requires a standalone outline`. Removing the subtraction builds. Replacing the band with `circle(d:14) - circle(d:10)` also builds.

Expected one solid with a through opening. The outer semiaxes are 7 and 5 mm. The inner semiaxes are 5 and 3 mm. Every point in the inner ellipse lies inside the outer one, so there are no curve intersections to resolve. The area is π(7 × 5 − 5 × 3) = 20π mm² and the volume is 40π mm³. The centroid is (0,0,1) mm.

Public Partdown 2 evidence from the [ear trim design, lines 23–29](https://github.com/starbucks005-alt/etl-lab/blob/ded4b3b256f0c9aa8d3e42b1b83c536eac3c0391/al-panel/3D_printer_files/scripts/copper_v1/ear_trim.part.txt#L23-L29) at `ded4b3b256f0c9aa8d3e42b1b83c536eac3c0391`, 2026-12-24 UTC, no detected root licence. It subtracts two ellipses and intersects the band with a rectangle. Please cover both sketch operators with exact elliptical boundaries.
