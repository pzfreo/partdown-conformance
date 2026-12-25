Related to #42. New numerical evidence for how a public Partdown 2 surface cut treats grid data. This concerns the surface evaluator independently of parsing nested plots.

[Grid and cut](https://github.com/jonathandanforth/z3-m-coupe-parts/blob/fc8cd546b621f0f411f4252ccc08416e573e6f6c/console-lid/source/lid/lid.part.txt#L55-L71) · [Published STEP](https://github.com/jonathandanforth/z3-m-coupe-parts/blob/fc8cd546b621f0f411f4252ccc08416e573e6f6c/console-lid/cad/console-lid.step) · [CC BY-NC 4.0](https://github.com/jonathandanforth/z3-m-coupe-parts/blob/fc8cd546b621f0f411f4252ccc08416e573e6f6c/LICENSE). Commit fc8cd546b621f0f411f4252ccc08416e573e6f6c, accessed 2026-12-25 UTC. Attribution to jonathandanforth. No compiler-generated reference geometry was used.

### Measurements

The crown underlying ADVANCED_FACE #13185 is #3940, a bicubic tensor spline with 7 × 17 control points, endpoint multiplicities four and simple interior knots. The source supplies 5 × 15 sample positions.

* Evaluate the published surface at its distinct knot pairs with Cox–de Boor recursion. All 75 points reproduce the source formula within 3 × 10⁻¹⁴ mm. These are interpolation sites, not control poles.
* For each row and column, form the cumulative sum of the **square roots of Euclidean chord lengths** and normalize to [0,1]. Maximum vector residual from the matching knot array is 3.12 × 10⁻¹⁶. Ordinary chord lengths give discrepancies up to 0.000916.
* Hold the transverse parameter at each sample and differentiate the resulting cubic three times by knot-weighted control differences. The maximum jump across the first and last interior knots is 1.46 × 10⁻⁹ in normalized parameter units. Every other jump exceeds 0.74. This is consistent with not-a-knot ends, even though the STEP explicitly contains those knots.

This gives a reproducible hypothesis for separable grids. Chord lengths in a given direction agree between rows or columns here. This cannot determine how uneven grid lines are combined generally.

### Separate parser control

Save this original as `grid.part` and run `partup build grid.part -o grid.step` on 0.2.4 Linux x86-64, e6ebf4b71843872f512358eb67f0a4e665521980.

```text
partdown 2
part "Arch" {
  sketch base on xy(0) { square = rect(8,8) }
  stock = extrude(base,10)
  let cap = [[[-6, -6, 5], [-3, -6, 5], [0, -6, 5], [3, -6, 5], [6, -6, 5]], [[-6, -3, 5], [-3, -3, 5], [0, -3, 5], [3, -3, 5], [6, -3, 5]], [[-6, 0, 5], [-3, 0, 5], [0, 0, 5], [3, 0, 5], [6, 0, 5]], [[-6, 3, 5], [-3, 3, 5], [0, 3, 5], [3, 3, 5], [6, 3, 5]], [[-6, 6, 5], [-3, 6, 5], [0, 6, 5], [3, 6, 5], [6, 6, 5]]]
  finish = cut(surface: cap, toward: [0,0,1])
}
```

Even with literal rows the parser reports expected ")" at 6:23. All samples have z=5. Cutting towards +Z should leave an 8 × 8 × 5 block of volume 320 mm³. A nested plot version also fails before reaching the cut.
