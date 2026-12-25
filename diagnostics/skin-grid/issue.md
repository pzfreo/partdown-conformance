Default Linux x86-64 UpPart CLI at `c310fa9ab6861a49434c8ad2daddef67e5749b8e`. Original independent controls.

Save as `skin.part` and run `uppart build skin.part -o skin.step`.

```text
partdown 2
part "Flat skin" {
  let grid_pts = [[[0, 0, 0], [4, 0, 0], [8, 0, 0], [12, 0, 0]], [[0, 3, 0], [4, 3, 0], [8, 3, 0], [12, 3, 0]], [[0, 6, 0], [4, 6, 0], [8, 6, 0], [12, 6, 0]], [[0, 9, 0], [4, 9, 0], [8, 9, 0], [12, 9, 0]]]
  plate = skin(grid_pts, thick: 2)
}
```

The CLI exits 1 at 3:29 with `expected coordinate pair` while reading the nested 3D points, before the skin can be evaluated.

Public Partdown 2 uses a let-bound row grid with `skin(inside, thick: thick)` in [face_plate.part.txt lines 11–29](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v4/face_plate.part.txt#L11-L29) and [face_plate_fit_test.part.txt lines 13–28](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v4/face_plate_fit_test.part.txt#L13-L28). Snapshot 0dfba3935868e6745859b5e3118919f703664e51, 2026-12-25 UTC, no detected root licence.

Please support parsing a grid of 3D points and its use by skin. For a plane-preserving patch spanning the outer rows and columns, both interpolating the samples and treating this uniform grid as a bicubic Bézier net give a flat 12 by 9 rectangle. Total thickness 2 gives volume 216 mm³ independently of the normal sign. This is a conditional planar check. The parser failure establishes no curved interpolation rule, parameterization, or offset direction. Those need independent evidence.
