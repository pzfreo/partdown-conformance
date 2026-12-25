Default Linux x86-64 UpPart CLI at `ec626ea0733bd74c05dd694f780d33728f906f50` fails to parse a single extrusion name inside `edges`.

Save this original fixture as `block.part`.

```text
partdown 2
part "Pad" {
  sketch plan on xy(0) {
    outline = rect(24,20)
  }
  solid = extrude(plan,6)
  finish = fillet(edges(solid),1)
}
```

Run `uppart build block.part -o block.step` with experimental features off. The CLI exits 1 with `block.part:7:30: expected ","`. Removing the finish line builds the block. The same parser failure occurs with an explicit sketch frame.

Two public MIT-licensed Partdown 2 designs provide the single-feature form.

* [Energy cell, line 11](https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/energy_cell.part.txt#L11), `4d02ad98e0f0fb1afeb032112c97254fdfded792`, 2026-12-23 UTC.
* [Box, line 9](https://github.com/jeffersonpikejr/deadfall/blob/74f2a2eda0c92a7e082ec7461ec5680c570da6f3/art/models/items_a/i_abx_box.part.txt#L9), `74f2a2eda0c92a7e082ec7461ec5680c570da6f3`, 2026-12-22 UTC.

The parser should accept the unary form. For an all-edge rolling-ball fillet, the expected result is the 22 × 18 × 4 inset box dilated by a unit ball. Six face slabs contribute 2(22·18 + 22·4 + 18·4), twelve quarter cylinders contribute π(22 + 18 + 4) and eight octants contribute 4π/3. Including the core gives 2696 + 136π/3 mm³. Check the selector's scope independently before making this conditional volume a regression assertion.
