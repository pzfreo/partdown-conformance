PartUp Linux x86-64 0.2.0, 20a73caa3a9642e2a360c5671e3bf658e283296c, default settings. This is a remaining mixed-profile case after #14. The washer and the half-ellipse intersection both build in this wheel.

Save as `notch.part` and run `partup build notch.part -o notch.step`.

```text
partdown 2
part "Notched plate" {
  sketch section on xy(0) {
    blank = rect(20,16,center:[0,0])
    oval = ellipse(8,4,center:[10,0])
    outline = blank - oval
  }
  plate = extrude(section,3)
}
```

The CLI exits 1 with `unsupported ellipse combination`. Reproduced with fresh output paths. The ellipse has radii 4 and 2, centred on the right edge of the rectangle. Its two crossings at (10, ±2) are transverse. Exactly half the ellipse lies inside the rectangle. Expect one solid with volume 3(320 − 4π) = 922.3008881569225 mm³.

Changing the minus to an intersection builds the complementary half ellipse of volume 37.699111843077524 mm³ (12π). The following independent through-cut control also builds and gives 922.3008881569227 mm³ measured by Quiddity 0.7.3.

```text
partdown 2
part "Notched plate" {
  sketch section on xy(0) {
    blank = rect(20,16,center:[0,0])
  }
  plate = extrude(section,3)
  sketch notch on xy(0) {
    oval = ellipse(8,4,center:[10,0])
  }
  trim = cut(notch)
}
```

[Public Partdown 2 region operators](https://github.com/starbucks005-alt/etl-lab/blob/ded4b3b256f0c9aa8d3e42b1b83c536eac3c0391/al-panel/3D_printer_files/scripts/copper_v1/ear_trim.part.txt#L23-L29), ded4b3b256f0c9aa8d3e42b1b83c536eac3c0391, 2026-12-24 UTC, no detected root licence. The design subtracts ellipses and intersects the resulting band with a rectangle. The rectangle-minus-ellipse example above is an original composition of the same region primitives and subtraction operation.
