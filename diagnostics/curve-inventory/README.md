# Which open inputs reduce to simpler curves?

Use the round 79 open IDs for a fixed snapshot. The example reads
only the constructor of the first operand from the frozen generator.
It does not execute any case, compiler or comparison.

```sh
git show e084ac20:observed/families/coverage/open.csv | tail -n +2 | cut -d, -f1 |
  cargo run --locked --offline -q --release --manifest-path original/Cargo.toml \
    --features observed --example curve_inputs |
  python3 diagnostics/curve-inventory/check.py
```

| Input class | IDs | Objects checked | Minimum indicator |
|---|---:|---:|---:|
| Periodic cubic profiles | 136 | 1,701 spans | 0.10915 |
| Periodic quintic profiles | 2 | 17 spans | 1.59059 |
| Nonplanar paths | 35 | 35 first spans | 0.38583 |
| Height nets curved in both directions | 79 | 79 nets | 0.33333 |
| Extruded cubic ridge | 8 | 8 nets | 1.33333 |

**Periodic profiles.** For degree d on a uniform unit knot vector,
the d-th derivative on a span is the d-th forward difference of the
d+1 active controls. The table gives the smallest norm. In every span
the active controls also contain a noncollinear triple. The local basis
is independent, so no span lies on a line. This rules out substitution
of the quadratic spans of round 77 even after reparametrization.
An ellipse would require two bounded polynomial coordinates on the
whole real line by polynomial identity. A hyperbola would require two
polynomials with constant nonzero product in asymptote coordinates.
A parabola has form (p,p²) after an affine change of axes and therefore
even maximum degree. An invertible affine change preserves the maximum
degree. Splitting the interval cannot alter these identities.

**Paths.** The absolute scalar triple product of differences from the
first control is nonzero for all 35. This rules out a planar beginning.
A polynomial segment lying on a fixed circular cylinder must have
constant transverse coordinates by the same boundedness argument.
A single circular helix cannot give the specified path. The four
straight paths belonging to the remaining twisted discs and gears are
excluded from this count.

**Height nets.** An affine spline coordinate is reproduced by its
values at the Greville abscissae, the averages of the three interior
knots of each basis function. Test each control row against its endpoint
line and repeat by column. By uniqueness of the tensor coefficients,
linearity in either parameter needs zero maximum error in that direction.
The smaller of the two errors exceeds 0.33 mm for 79 inputs. This
excludes the particular ruled construction of round 58.

In the other eight, the height is independent of v. All columns in
the u direction have controls (3,3,3,7,7,7) and a double knot at ½.
Inserting that knot once gives two cubic Bézier spans with heights
(3,3,3,5) and (5,7,7,7). They give z = 3 + 2t³ and
z = 7 − 2(1−t)³ in their respective local parameters 0 ≤ t ≤ 1.
Their slopes agree at the join and their second derivatives differ.
An exact cubic profile command with independent spans would suffice
for the base. A through-point list alone does not establish that law.
All 260 distinct IDs remain uncredited by this diagnostic.
