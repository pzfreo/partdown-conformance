Linux x86-64, PartUp 0.2.4 at e6ebf4b71843872f512358eb67f0a4e665521980. Original control for sketch union. The outlines cross transversely, with no tangent or coincident edges.

Save this as tab.part and run `partup build tab.part -o tab.step`.

```text
partdown 2
part "Tab" {
  sketch profile on xy(0) {
    oval = ellipse(4,4,center:[0,0])
    base = rect(5,6,center:[2.5,0])
    outline = oval + base
  }
  solid = extrude(profile,3)
}
```

Observed `unsupported ellipse combination`. Replace only `ellipse(4,4,center:[0,0])` by `circle(r:2,center:[0,0])`. The identical region builds and measures 108.84955592153881 mm³. The rectangle covers the right semicircle, so the volume must be 3 × (30 + 2π) mm³. The common chord is internal to the union.

For a genuinely noncircular control use `ellipse(4,6,center:[0,0])`. Both operand orders are refused. The full ellipse and the rectangle extruded independently measure 18π and 90 mm³ respectively. Union adds exactly the left half, so its expected volume is 90 + 9π mm³. The first, equal-axis control avoids the endpoint tangencies of this second variant.

This concerns sketch addition, distinct from the prior subtraction and intersection cases.
