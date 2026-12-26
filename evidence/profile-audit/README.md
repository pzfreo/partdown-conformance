# Which exact curves do the remaining 26 requests need?

26 December 2026 UTC. The [per-ID register](sections.csv) classifies all
24 first gaps labelled rational conic and both labelled Gn curve in the
[current case index](../../results/cases.csv). Occurrences include repeated
data within a request. They do not count distinct parts or extra tests.
All 26 remain B. The checks exclude several specific substitutions.
They cannot establish the absence of other Partdown expressions.

| Requested section | IDs | Occurrences | Evidence needed |
|---|---:|---:|---|
| Hyperbola | 10 | 12 | Finite hyperbolic segment with specified endpoints, tangents and weight |
| Asymmetric parabola | 6 | 6 | Exact meridian with nonuniform speed, including its endpoint at the axis |
| Elliptic flank | 8 | 5,524 | Individual trimmed elliptic segments in an ordered path |
| G² section | 1 | 2 | Order 2 with the supplied negative thumbweight |
| G³ section | 1 | 2 | Order 3 with the supplied negative thumbweight |

## Why the distinctions matter

For the [Springcraft rational quadratic](../../upstream/protocol/src/profile.rs#L26-L37)
write the controls as A, P and B, where P is the tangent intersection.
In their barycentric coordinates (u,v,z) the homogeneous curve has
coordinates ((1−t)², 2wt(1−t), t²). Thus v² = 4w²uz. All the control
triangles are nondegenerate. On the line at infinity u+v+z = 0,
the equation becomes u² + (2−4w²)uz + z² = 0 with discriminant
16w²(w²−1). All these weights are positive. The sign distinguishes
hyperbolic, parabolic and elliptic sections.

* The ten hyperbolic requests cover six conic profiles, two axis
  crossings and two surface pairs. A finite polynomial spline cannot
  trace even one open span of a nondegenerate hyperbola exactly. After
  an affine change of coordinates the equation is xy = 1. If both
  coordinates are polynomials on a span, the identity forces both
  to be constant. This also rules out interpreting a reported cubic
  interpolant as an exact hyperbola by adding more samples.
* All six tips have A = (0,0), P = (4,0), B = (8,8), w = 1. The
  squared distances from P to B and A have ratio 5. The symmetric
  three-station construction would require equal legs. The
  [meridian experiments](../../pilots/parabolic/tip/README.md)
  test three parameter choices for this specific parabola.
* Every elliptic segment in these records belongs to a gear. A circle
  requires equal tangent lengths from P to A and B. Here the longer
  leg exceeds 1.07 times the shorter in every occurrence. The checker
  compares 10000 times the larger squared length against 11449 times
  the smaller. The bound describes these inputs only. It is not a
  scoring tolerance. The [gear controls](../../pilots/gear-profiles/README.md)
  separately check the nominal gear command.
* The [Gⁿ definition](../../upstream/protocol/src/profile.rs#L38-L54)
  uses a different weight convention. In the basis A−P, B−P, the
  second coefficient is (1−f)p₂. At t = 0 its leading term is
  (1−w)tⁿ⁺². The first coefficient has nonzero first derivative
  −1/(1−w). Thus the transverse departure from the endpoint tangent
  starts at degree four for the order-two case and degree five for
  the order-three case. A regular cubic polynomial span cannot have
  either departure. Negative thumbweights are not negative conic weights.

## Evidence boundary

The public Partdown 2 [path reference](https://github.com/pzfreo/partup/blob/bfd49f5ea9fd4b231e33618274abbf58b44f2207/docs/guide/partdown-2/reference/paths.md)
and [profile reference](https://github.com/pzfreo/partup/blob/bfd49f5ea9fd4b231e33618274abbf58b44f2207/docs/guide/partdown-2/reference/profiles.md)
were checked at bfd49f5ea9fd4b231e33618274abbf58b44f2207, PartUp 0.2.7,
Apache-2.0, accessed 26 December 2026 UTC. They document circular arcs,
interpolating splines, a symmetric parabolic example and ellipse regions.
They do not establish these particular segment forms. Describing a
whole ellipse leaves the trim interval and path connections unspecified.
No geometry was generated or fitted in this audit.

## Reproduce

The checker scales the original binary64 coordinates by 2¹⁰⁷⁴ using
integer arithmetic. Determinants and squared length comparisons are exact
for the recorded inputs. Node 24.22.3 was used.

~~~bash
set -euo pipefail
node evidence/profile-audit/check.mjs | cmp - evidence/profile-audit/sections.csv
~~~

## Can the periodic plots in PartUp 0.2.8 cover the last two splines?

26 December 2026 UTC. No finite path of cubic interpolants can preserve
either of these [Springcraft profiles](../../upstream/protocol/src/profile.rs#L26).
This includes the periodic cubic interpretation supported by the
[public lamp and its STEP](../discovery/dec26/lamp/README.md) and used in
[three successful turns](../../pilots/v028/README.md). Both remain B.
We still need evidence for an exact degree-five path or equivalent.

| Frozen ID | Quintic spans | Spans excluding lower-degree rational segments |
|---|---:|---:|
| fillet-surface-pair-matrix-09c377f2ba621343 | 7 | 7 |
| fillet-surface-pair-matrix-5abbb4a875584fcb | 10 | 10 |

Run `node evidence/profile-audit/quintic.mjs` from the repository root.
It reads the first operand of each request and checks the unit-spaced
knots and repeated controls. For uniform unit knots the derivative
control polygon consists of successive differences, since the degree
divided by the corresponding knot interval equals one. After four
derivatives we have a linear spline. On each local interval [0,1] the
fourth derivative runs from the fourth difference U to its successor V.
The degree-four and degree-five coefficients of the original span are
therefore U/24 and (V−U)/120. The checker proves det(U,V) is nonzero
using integer arithmetic on the recorded binary64 inputs.

This rules out even a change of parameter. Choose independent linear
coordinates X,Y so that X has degree five and Y cancels the fifth
coefficient and has degree four. The monomials XⁱYʲ with i+j ≤ 4 have
distinct degrees 5i+4j. Equality for two pairs would require a nonzero
difference of at least five in j. Thus no nonzero polynomial of total
degree at most four vanishes on even an open part of this span.

A planar rational segment of degree at most four lies on an implicit
curve of degree at most four. Indeed a generic line meets the image in
at most four points, by substitution into the line equation and clearing
the common denominator. Each such segment can therefore meet a requested
span at only finitely many points. Adding more cubic segments, arcs or
sample stations cannot give an exact translation.
