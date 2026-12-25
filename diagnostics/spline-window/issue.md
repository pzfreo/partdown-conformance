UpPart CLI 0.2.0, 20a73caa3a9642e2a360c5671e3bf658e283296c, Linux x86-64, default options. The parser accepts the point list in isolation. Intersecting this closed outline with a rectangle is rejected.

Save as window.part and run `uppart build window.part -o window.step`.

```text
partdown 2
part "Straight edge" {
  sketch plan on xy(0) {
    outline = path([0,0],line([8,0]),spline([[8,2],[8,4],[8,6]]),line([0,6]))
    window = rect(6,10,center:[7,3])
    edge = outline & window
  }
  block = extrude(plan, 5)
}
```

Observed twice with fresh output paths, exit 1 with `spline paths need a standalone outline`.

Expected a single 4 × 6 × 5 solid with volume 120 mm³. The equally spaced collinear points trace the right side of [0,8] × [0,6]. The window covers [4,10] × [−2,8], so the intersection retains exactly half the rectangle. Neither crossing is at a spline endpoint or on the spline. The same region operation would be useful for clipping a curved outline before revolution.

Independent controls with the same executable and a separate STEP reader

* Delete the window and edge assignments and extrude outline. Volume 240 mm³.
* Replace just the spline command with `line([8,6])` and retain the intersection. Volume 120 mm³.

Public Partdown 2 evidence for the components includes the [shuttlecock outline](https://github.com/gerardoortega74-rgb/volante-de-badminton-3d/blob/7beab763981e05a3464361725a39c6c428eeb160/project/cuerpo.part.txt#L26) at 7beab763981e05a3464361725a39c6c428eeb160, 24 December 2026 UTC, no detected root licence, and [region operations](https://github.com/starbucks005-alt/etl-lab/blob/ded4b3b256f0c9aa8d3e42b1b83c536eac3c0391/al-panel/3D_printer_files/scripts/copper_v1/ear_trim.part.txt#L23-L29) at ded4b3b256f0c9aa8d3e42b1b83c536eac3c0391, 24 December 2026 UTC, no detected root licence. The reproducer is original.
