# Partdown 2 open spline in a mixed path

[Let Azan Code, MIT](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/LICENSE), commit fa2d53449a3dfe7c8356695c60f2af1f716740a7,
23 December 2026, accessed 26 December 2026 UTC.
The [Partdown 2 knob](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/city-stomping-dragon/source/knob.part.txt#L8-L9)
and [published assembly](https://github.com/letazancode/claude-3d-builds/blob/fa2d53449a3dfe7c8356695c60f2af1f716740a7/builds/city-stomping-dragon/city-stomping-dragon.step)
provide an open spline segment between two straight segments in a closed path.

In radius and height the preceding line ends at (6, 0) mm. The three
spline points are (7.6, 7), (6.4, 14) and (7, 18). Knob product #21352
has two shared meridians, curves #21488 and #21508 on faces #21539 and
#21546. They are cubic with knot multiplicities 4, 3, 3, 4. Each group
of four consecutive poles with stride three gives one Bézier span.

Set successive parameter increments to chord length raised to α,
normalized to make the first interval one. At α = ½ this predicts knots
0, 1, 1.9945246280477908 and 2.7450538352125893. Compare the unique
global cubic through all four points by Lagrange interpolation with the
STEP meridian at fractions 0, ⅓, ⅔ and 1 of each span. Four distinct
values determine a cubic on each interval. Both seams give the same
maximum discrepancy over the checked positions.

| Spacing | Maximum distance (mm) |
|---|---:|
| Uniform | 0.367381 |
| Centripetal | 3.67 × 10⁻¹⁵ or less |
| Chord length | 0.218339 |

This agrees with four-point not-a-knot interpolation. The example
cannot distinguish implementations giving that same polynomial or
establish endpoint conditions for longer lists. It supplies no explicit
degree, knot vector or periodic control polygon.

## Springcraft implications

[The 152 spline cases](../lamp/README.md#why-the-requests-stay-open)
include 141 cubic requests. Even these require explicit periodic controls.
Passing those coordinates as interpolation sites changes the requested
curve. The six linear, three quadratic and two quintic requests also
lack evidence for supplying their degree. Keep all 152 open.
[PartUp #157](https://github.com/pzfreo/partup/issues/157) tracks this observation.

Run `node evidence/discovery/dec26/knob/check.mjs /path/to/city-stomping-dragon.step`
from the repository root. The reader checks the assembly blob, named
product, connected face boundaries and both original seam curves. No
compiler output or Springcraft scores enter the interpolation comparison.
