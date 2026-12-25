Linux x86-64 default PartUp CLI c310fa9ab6861a49434c8ad2daddef67e5749b8e. Save as `tab.part` and run `partup build tab.part -o tab.step`. Change just chamfer to fillet and use a second output path.

```text
partdown 2
part "Trim upright" {
  sketch plan on xy(0) { outline = rect(18,14,center:[0,0]) }
  stock = extrude(plan,6)
  edge = chamfer(edges(near: [9,7,3]),2,run_on: false)
}
```

Both exit 1 with `expected ")"` at the comma after 2 (line 5, column 40 or 39). Removing only `,run_on: false` lets each build.

Public Partdown 2 examples use this named option for [chamfer](https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/hinge_plate.part.txt#L32-L33) at 4d02ad98e0f0fb1afeb032112c97254fdfded792 (2026-12-23 UTC, MIT) and [fillet](https://github.com/matthewyongenwang-coder/fence-without-barriers/blob/f144b2e71330b144dd697f866331652602d22a59/cad/source/deck.part.txt#L70) at f144b2e71330b144dd697f866331652602d22a59 (2026-12-23 UTC, CERN-OHL-S-2.0). The examples establish spelling. They do not resolve general propagation behaviour.

In this independent control the selected upright ends at sharp corners, with no tangent continuation at either end. The equal chamfer removes a triangular prism of volume 6 × 2²/2, leaving 1500 mm³. A radius 2 fillet removes 6 × (4 − π), leaving 1488 + 6π mm³. Both should parse and preserve the other three uprights.
