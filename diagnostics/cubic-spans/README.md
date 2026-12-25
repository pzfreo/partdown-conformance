# Four through-points per cubic span

The [public syntax](../spline-path/issue.md) allows point-list splines.
The [four-point control](../closed-spline/README.md) suggests cubic
interpolation with chord-length parameters on PartUp 0.2.2. Here each
segment has its own start and three further points. This avoids a
periodic end condition. The interpolation law is a tested hypothesis
for these programs.

## Regular octagon

Take four successive controls a,b,c,d of a unit-knot cubic. In local
parameter t from 0 to 1 its polynomial is

    P(t) = (a+4b+c)/6 + At + Bt² + Ct³
    A = (c−a)/2, B = (a−2b+c)/2, C = (−a+3b−3c+d)/6.

On a regular octagon, reflection takes P(t) to P(1−t). Choose samples
at 0, u, 1−u, 1. The outer chords have the same length. Set their
length divided by u equal to the middle length divided by 1−2u.
For [radius 4](ring.part) the outer minus middle speed is +0.00703751
at u=¼ and −0.01110512 at u=⅜. Continuity gives a root. Scaling
changes both speeds by the same factor. [The translator](../../observed/families/cubic.py)
bisects the bracket and checks both outer speeds against the middle
one. Thus the chord-length parameters normalized to [0,1] recover the
original parameters. Four distinct samples determine a unique cubic.

[The check](check.py) uses the complete bottom boundary of an
independent extruded prism. For three consecutive normalized knots
u,v,w the control point of the polynomial is

    P(0) + A(u+v+w)/3 + B(uv+uw+vw)/3 + Cuvw.

This is its symmetric multi-affine form, giving P(t) on the diagonal.
All six STEP controls on each of eight spans agree within 10⁻¹² mm.
Twice the integral of x dy around the polynomial boundary gives
81.75938423889447 mm³. Quiddity measured 81.75938423889451 mm³.

~~~sh
partup build diagnostics/cubic-spans/ring.part -o target/ring90.step
python3 -B diagnostics/cubic-spans/check.py target/ring90.step
original/target/release/examples/oval_mass target/ring90.step
~~~

## Testing irregular spans

[Results](results.csv) cover the 136 cubic IDs of the [earlier audit](../closed-spline/README.md).
The [checker](certify.py) uses only original input constructors.
The affine-parameter argument in that audit applies on each separate
span. Therefore four through-points on one whole span must cut three
chords with equal lengths per unit of original parameter.

Write V(a,b) = A+B(a+b)+C(a²+ab+b²), the secant velocity.
The difference of adjacent squared speeds factors as

    |V(a,b)|² − |V(b,c)|² = (a−c) D(a,b,c)
    D = [B+C(a+b+c)] · [V(a,b)+V(b,c)].

Four samples require D(a,b,c) = D(b,c,d) = 0. The columns give
successive sufficient tests for impossibility.

* **value** checks a strict sign for D on 0 ≤ a ≤ b ≤ c ≤ 1.
* **gradient** checks the same strict sign across all three partial
  derivatives on that tetrahedron. Advancing the triple strictly
  changes D.
* **endpoints** fixes the first and last sample at 0 and 1. On
  each subtriangle of 0 ≤ b ≤ c ≤ 1, at least one of D(0,b,c)
  and D(b,c,1) has a strict sign.
* **undecided** records the remaining spans without drawing a conclusion.

To certify signs, homogenize D to degree three in (a,b,c,h).
Polarization by inclusion-exclusion gives six times the trilinear
form. A convex combination of vertices in each argument preserves
a strict common sign on vertex triples. Replacing one argument by a
coordinate direction tests the corresponding derivative. Triangle
midpoint subdivision doubles h to retain integer coordinates. The
input doubles are converted exactly to fractions with a common
power-of-two denominator. All sign checks use integers.

Across 1,701 spans the counts are 536, 480, 631 and 54 respectively.
133 IDs have at least one certified obstruction. Only the three
octagonal revolutions survive this screen. This result concerns
four samples per whole span. It leaves other partitions and
interpolation laws open.

~~~sh
tail -n +2 diagnostics/closed-spline/chords.csv | cut -d, -f1 | sort -u |
  original/target/release/examples/curve_inputs |
  python3 -B diagnostics/cubic-spans/certify.py | diff - diagnostics/cubic-spans/results.csv
~~~
