# Which sweep inputs need twist?

26 December 2026 UTC. The [54 open sweeps](paths.csv) still lack
an evidenced path expression. Of 35 cubic paths, only three require a
nonzero twist that changes the cross section. This narrows the syntax
to seek. It does not justify dropping any requested parameter.

## What the sources establish

The [Partdown 2 sweep reference](https://github.com/pzfreo/partup/blob/96a943ebb4fad09c5cc109e0fdea1924e3c3e8a9/docs/guide/partdown-2/reference/sweeps.md)
(Apache-2.0, committed and accessed 26 December 2026 UTC) documents
a scalar bend radius, including a terminal tangent point, and spatial
spline interpolation for tubes. The current guide and this pin had
identical Git blob 91789a9bf1fe008920466c5a06f1164b8f5f1705 at review.
The [Partdown 3 hose measurements](../../hoses/issue.md) separately
establish passage through supplied points in three published hoses.
Neither establishes a knot and control input. See the [earlier syntax
review](../../syntax-audit/paths-and-matrices.md) for scope.

## 35 cubic paths

[Springcraft](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#L489-L508)
carries the section in the normal plane with a rotation-minimizing
frame and adds twist uniformly in arc length.

| Section | Zero twist | Nonzero twist | What the section needs |
|---|---:|---:|---|
| Centred disc, cap edits | 11 | 0 | Exact spine and normal disc |
| Centred disc, ordinary | 3 | 8 | Exact spine and normal disc |
| Offset disc | 4 | 1 | Transport of the centre |
| Four lines alternating with four arcs | 6 | 2 | Transport of the outline |

A centred disc is the set x²+y² ≤ r². At any station a rotation of the
normal axes preserves it exactly. All eight twisted centred discs thus
have the same occupied set under any twist. Geometry alone cannot test
twist handling there. An offset disc moves its centre. A section with
straight sides has no continuous rotational symmetry. For these thirteen
orientation-sensitive sections even zero twist requires the right frame.
The three nonzero twists also require the specified arc-length law.

### Why direct interpolation changes every spine

Number the controls from zero. P₀ is the origin and P₁ lies on positive
Z. All successive control heights increase by more than 1.50 mm.
The Z derivative is a quadratic B-spline with strictly positive
coefficients, so the curve crosses the height of P₁ exactly once.

At the end of the first nonempty knot span the weight of P₀ is zero.
The remaining weights are nonnegative, sum to one and give positive
weight to at least one control beyond P₁. This follows from the simple
interior knots, or from endpoint clamping for a single span. Hence the
crossing is strictly inside the first span. There the transverse
coordinates are a positive combination of the projections of P₂ and
P₃. Their absolute 2D determinant exceeds 0.16 mm² in every case, so
this combination cannot vanish. The curve misses P₁. This excludes
passing the controls directly to any interpolating spline even if its
parameterization is unknown.

The [cap cases](../../../../results/pilot127/README.md) share a single
cubic Bézier spine. Its x coordinate is 6t², so it cannot visit (0,0,5).
Three of the eleven also require a two-distance chamfer. All 24 ordinary
cubic paths have interior knots. Evidence for just a cubic Bézier tube
would warrant revisiting the cap stocks first.

## 19 two-bend paths

Each requires two circular intervals of nonzero angle with different
positive radii. The smallest absolute difference in their curvature
magnitudes is over 0.00272 per mm. A common radius fixes the same
curvature magnitude on both. Allowing a terminal tangent point does
not supply independent radii. A chain of joined solids would bypass
the requested sweep.

## Reproduction

From the repository root, using Node 24.22.3, read only the archived
requests selected by their first missing operation. Identical repeated
sweep data inside an ID count once. Blank fields are inapplicable.
These checks do not generate geometry or change judge tolerances.

~~~sh
d=evidence/discovery/dec26/sweeps
node "$d/check.mjs" | cmp - "$d/paths.csv"
~~~
