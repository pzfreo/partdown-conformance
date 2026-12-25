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
