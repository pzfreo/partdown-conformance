# Can the knot samples supply the public point list?

[UpPart #71](https://github.com/pzfreo/uppart/issues/71) ·
[Control and provenance](issue.md) · [Per-profile measurements](chords.csv)

The [four-point test](chords.part) separates chord length from uniform
spacing. The successive distances are 5, 6 and 5. On the supplied
[0.2.2 binary](../release022/README.md), the exported cubic has knots
0, 5, 11 and 16 with multiplicities 4, 1, 1 and 4. The single cubic
polynomial through those samples at those parameters, with u = t − 8, is

    x = 6 + u (229 − u²) / 220
    y = 4 (64 − u²) / 55.

Integrating twice y dx over −8 ≤ u ≤ 8 gives volume
3903488/45375 mm³. The reader measured 86.0272837465565 mm³.
This is evidence for this input on one build. No general periodic
interpolation rule follows from it.

For a unit-knot periodic cubic the consecutive knot positions are
(Pᵢ + 4Pᵢ₊₁ + Pᵢ₊₂)/6. To preserve the original knot intervals up
to a common scale, a chord-length interpolator supplied with those
positions needs equal chords. Of 136 IDs with 170 periodic cubic
profiles, 133 IDs have unequal intervals, with a minimum spread of
0.10302999628 mm among the unequal profiles. For the remaining three
tangent-to-axis cases, closure and the end conditions are essential.
[loop.part](loop.part) rejects a closed list even for equally spaced
samples. The two-segment control has different curvature.
This rules out relying on direct knot substitution. It leaves alternative
parameterizations and future explicit control-net syntax open.

From the root, build the input inspector as in the
[curve inventory](../curve-inventory/README.md). This only reads
the public constructor data. No benchmark execution is required.

~~~sh
tail -n +2 diagnostics/closed-spline/chords.csv | cut -d, -f1 | sort -u |
  original/target/release/examples/curve_inputs |
  python3 diagnostics/closed-spline/check.py | diff - diagnostics/closed-spline/chords.csv
dir=$(mktemp -d)
"$UPPART" build diagnostics/closed-spline/chords.part -o "$dir/chords.step"
original/target/release/examples/oval_mass "$dir/chords.step"
~~~

## Why extra through-points do not repair 133 IDs under this model

This conditional test addresses one regular C¹ piecewise polynomial
interpolator of degree at most three, with its only breaks at samples,
and parameter increments proportional to successive chord lengths.
It assumes a single traversal of the requested smooth profile. It
does not assert that Partdown specifies such an interpolator.

For each unit span with active controls A,B,C,D the cubic Bézier
controls are

    P = (A + 4B + C)/6
    Q = (2B + C)/3
    R = (B + 2C)/3
    S = (B + 4C + D)/6.

Every forward control edge projects strictly positively on S−P.
The derivative is a positive multiple of a convex combination of
these edges, so it never vanishes. The audit checks that each span
is noncollinear and genuinely cubic, and adjacent third derivatives
−A + 3B − 3C + D differ, including at closure.

**Parameter scale.** On any one span, take linear combinations of the
two coordinates to obtain a cubic f(t) and a nonconstant polynomial
g(t) of degree one or two. The linear case immediately recovers t.
In the quadratic case, completing the square expresses t² in terms
of g and t. Substituting twice gives f = a(g) + t b(g), with b a
nonzero linear polynomial because the cubic coefficient survives.
Thus the original parameter is a rational function of the coordinates.
For another polynomial traversal this gives a rational parameter
change on each open subarc. A nonconstant denominator in lowest terms
would give a pole of the composed cubic over the complex numbers,
contradicting polynomiality. Comparing degrees forces an affine
change. Continuity of the nonzero derivative forces the same scale
on adjoining spans. Since the third derivatives differ, there must
be a sample at every original break.

**Length bounds.** Each original unit interval must therefore consume
the same total sample chord length. The triangle inequality bounds it
below by |S−P| and above by the arc length. Integrating the Bézier
derivative bounds arc length by |Q−P| + |R−Q| + |S−R|. On 133 IDs,
one span's lower bound exceeds another's upper bound even after
allowing arbitrarily many extra samples. The smallest certified gap
is 0.049177369923 mm. The checker uses exact fractions for the supplied
binary coordinates, integer square roots rounded down at 10⁻¹² mm
and one extra unit for each upper bound. These bounds concern the
parametric representation only. No judge tolerance changes.
