# Partdown 2 profile evidence for round 14

Reviewed 25 December 2026 UTC against Springcraft 3.1.1 at
[a3d86dc4](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/profile.rs#L26-L37).
The [pilot](../results/pilot14/record.json) and
[expansion](../results/round14/record.json) retain the actual requested
control data in operand A of every case. Each original verdict is
unsupported. These were originally **B - No public evidence either way**. They are open to revision when new examples establish the
missing forms. No compiler rejection is implied.

## Periodic splines

The [public profile review](discovery/README.md#follow-up-on-planar-profiles)
covers 114 source files with spline calls. The [register](discovery/candidates.csv)
records the source links, pins, observation dates and licences. The
only named argument observed in those calls was `smooth:`. No example
established that the list supplies periodic control vertices with a given
degree and knot vector. A control vertex generally lies off the curve,
so interpolation through those points would change the requested shape.

* All 60 spline-prisms use periodic cubics. Springcraft closes a
  [control polygon](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L4657-L4668)
  by repeating the first three points. For uniform knots a cubic at a
  full interior span boundary takes the weighted sum (P₀ + 4P₁ + P₂)/6
  of the adjacent controls, generally different from P₁.
* [Low-degree prisms](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/hair.rs#L158-L195)
  include three quadratics and six degree-one splines. Degree one has
  straight spans. Supplying a polygon would discard the requested spline
  representation and its knot data. Springcraft provides no such
  constructor alternative for this profile.

## Rational conics
On 26 December the [new path guide and quadratic check](../pilots/parabolic/README.md)
established the symmetric weight-one form for all six parabolic sections.
The six hyperbolas still require independent evidence. The review below
records what was known on 25 December.

The [Springcraft conic profiles](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/conics.rs#L347-L396)
include six parabolic and six hyperbolic sections. Each requires a
quadratic with control points A, P, B and weights 1, w, 1. At parameter
one half the position is (A + 2wP + B)/(2 + 2w). Endpoints alone lose
the apex and weight. A circular arc through the midpoint also changes
the curve. Neither an ellipse nor a circular arc has a parabolic or
hyperbolic segment.

The [pinned profile guide](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/guide/partdown-2/reference/profiles.md)
(PartUp e6ebf4b7, Apache-2.0, reviewed 2026-12-25 UTC) describes ellipse
profiles. Neither that guide nor the public review establishes a syntax
for these exact conics. This guide documents one implementation's subset.
No inferred curve replacement was used.

## Gear flanks

On 26 December 2026 UTC the [nine nominal gear controls](../pilots/gear-profiles/README.md)
showed that using the same tooth count, module, pressure angle and
backlash in the documented Partdown 2 gear command changes all nine
cross sections on the tested build. All eight affected IDs remain B.
The [three unrelated toothed parts](../results/pilot133/README.md)
retain their existing results.

## Remaining section types

The [26 December per-ID audit](profile-audit/README.md) separates
hyperbolic sections, asymmetric parabolas, trimmed gear flanks and
the two orders of Gⁿ section. It includes all remaining first gaps
for rational conics and Gⁿ curves.
