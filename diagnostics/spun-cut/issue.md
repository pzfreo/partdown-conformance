Linux x86-64, supplied PartUp 0.2.0 CLI at 20a73caa3a9642e2a360c5671e3bf658e283296c with default options. Save as plate.part and run `partup build plate.part -o plate.step`.

```text
partdown 2
part "Ports" {
  sketch blank on xy(0) { base = rect(12,12,center:[0,0]) }
  stock = extrude(blank,3)
  sketch bottom on xy(-1) { lower = circle(r:1,center:[4,0]) }
  sketch top on xy(4) { upper = circle(r:1,center:[4,0]) }
  port = cut(loft: [bottom, top])
  ports = spin(port, count: 4, about: z)
}
```

Observed twice with fresh destinations, exit 1 with `kernel: spin requires additive sweeps`. Removing only the ports assignment builds and the independent reader measures 422.5752220392306 mm³, in agreement with 432 − 3π.

Expected four through ports. Identical end circles at z = −1 and 4 define a straight bore through the 3 mm plate. Four quarter-turn positions (±4,0) and (0,±4) keep radius-one circles disjoint with at least 1 mm of material to each plate edge. The remaining volume should be 432 − 12π mm³. Four explicit cuts build and measure 394.3008881569225 mm³.

The [public Partdown 2 compressor shaft](https://github.com/jscott3201/kelva-bms/blob/67b47ba79d3826354558cd33c8363c63139efcbf/web/part-kit/refrigerant/parts/compressor_shaft.part.txt#L13-L14) spins a named loft cut about Z. The [exhaust curb](https://github.com/jscott3201/kelva-bms/blob/67b47ba79d3826354558cd33c8363c63139efcbf/web/part-kit/air/parts/exhaust_curb.part.txt#L19-L20) gives an additive counterpart. Both are at 67b47ba79d3826354558cd33c8363c63139efcbf, 24 December 2026 UTC, [repository licence](https://github.com/jscott3201/kelva-bms/blob/67b47ba79d3826354558cd33c8363c63139efcbf/README.md#licence) Apache-2.0 or MIT. The designs establish usage. The dimensions and calculation above are independent.
