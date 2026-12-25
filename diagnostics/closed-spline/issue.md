PartUp CLI 0.2.2 at 7d12454cb62d1c1c8df58aae1028d05ea97ebbe1 on Linux x86-64. The following original point list returns to its start. Save it as loop.part and run `partup build loop.part -o loop.step`.

~~~text
partdown 2
part "Chord intervals" {
  sketch plan on xy(0) {
    panel = path([2,0],spline([[0,2],[-2,0],[0,-2],[2,0]]))
  }
  body = extrude(plan,2)
}
~~~

Two fresh builds gave `kernel: invalid input: a single-segment loop must be a closed curve`. Both endpoints are exactly (2,0). Please support a closed through-point spline, or identify the missing closure condition in the diagnostic if periodic parameterization or tangent continuity is required.

For example, a periodic C² cubic through these points with equal knot intervals has first quarter x = 2 − 3t² + t³, y = 3t − t³ for 0 ≤ t ≤ 1. Quarter turns of that span meet with equal positions and first and second derivatives. Each quarter is monotone, so this is a simple closed curve. Its area is 4∫x dy = 12.2 and the volume would be 24.4 mm³ under this convention. This is an independently testable example of a possible interpretation. Public point-list evidence does not settle the periodic boundary conditions.

A control replaces the panel line with

~~~text
    panel = path([2,0],spline([[0,2],[-2,0]]),spline([[0,-2],[2,0]]))
~~~

This builds. The two separate symmetric quadratics y = ±(2 − x²/2) enclose area 32/3. An independent STEP reader gives volume 21.333333333333343 mm³. The control checks closure with two segments and intentionally has different curvature.

[Public Partdown 2 point-list spelling](https://github.com/gerardoortega74-rgb/volante-de-badminton-3d/blob/7beab763981e05a3464361725a39c6c428eeb160/project/cuerpo.part.txt#L26), commit 7beab763981e05a3464361725a39c6c428eeb160, 24 December 2026 UTC, no detected root licence.
