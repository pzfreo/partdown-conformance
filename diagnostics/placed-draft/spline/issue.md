PartUp 0.2.4, Linux x86-64, e6ebf4b71843872f512358eb67f0a4e665521980.

Save as `flag.part` and run `partup build flag.part -o flag.step`.

```text
partdown 2
part "Arch" {
  sketch plan on xy(0) {
    foot = path([-4,-3],line([4,-3]),line([4,0]),spline([[0,0],[-4,0]]))
  }
  body = extrude(plan,0.5,draft:30 deg)
}
```

Observed `kernel: unsupported: drafting an extrusion face`. The same refusal occurs at 45°. Both angles build if the final spline is replaced by `line([-4,0])`. The original spline at zero draft also builds and measures 12 mm³.

### Expected

The three equally spaced collinear points describe the top edge of an 8 × 3 rectangle, with no change in tangent. At height z the inward displacement is t = z tan θ. The area is (8−2t)(3−2t) and stays positive everywhere. Integration over 0 ≤ z ≤ 0.5 gives 12 − 2.75 tan θ + tan² θ/6 mm³. The line controls agree at 10.4678423152841 and 9.41666666666667 mm³ respectively. A change in edge representation alone should preserve that result.

For a separate curved control, change the middle sample to [0,2]. Zero draft measures 52/3 mm³. Both nonzero drafts give the same unsupported diagnostic. The symmetric interpolating parabola y = 2 − x²/8 has minimum curvature radius 4 mm, well above the maximum displacement of 0.5 mm. Regular inward offsets along spline faces could also represent unequal bevels on upright curved walls. This is a capability request for the curved case, separate from the straight-edge inconsistency.

Public syntax examples and pinned provenance for [draft](https://github.com/pzfreo/partdown-conformance/blob/e1acd57211d4caa1a8e68bcf1424c908495e93df/diagnostics/placed-draft/README.md) and [spline](https://github.com/pzfreo/partdown-conformance/blob/e1acd57211d4caa1a8e68bcf1424c908495e93df/diagnostics/spline-path/issue.md).
