# Spline finishes crossing a smooth join

26 December 2026 UTC. [PartUp #170](https://github.com/pzfreo/partup/issues/170)
on the [57c7ebded binary](../README.md#reproduction). These nine original
Partdown 2 controls and the archived-input calculations below give no new
Springcraft marks. The existing case programs retain every span and witness.

## Nine controls

Each row tests a single parabola x = 10 − z²/8 from −4 to H, with a
finish of 0.5 mm. The first two columns have the same H = 0.125 and
identical geometry. The third raises H to 1 so the contact stays on
the last span.

| Finish | One span | Split at 0 | Split at 0 with higher cap |
|---|---|---|---|
| Circular fillet | [Built](rim-whole.part) | [Next face all round](rim-split.part) | [Built](rim-deep.part) |
| Circular chamfer | [Built](bevel-whole.part) | [Sections do not fit](bevel-split.part) | [Built](bevel-deep.part) |
| Vertical fillet | [Built](corner-whole.part) | [Crosses onto next face](corner-split.part) | [Built](corner-deep.part) |

[Station verification](stations.mjs) checks the four positions per
span against the parabola and the proportionality of parameter
increments to square roots of chord lengths. Under the [four-station
rule](../../../evidence/discovery/dec26/knob/README.md) the interpolating
cubic is this quadratic by uniqueness. In the vertical fillet the
second coordinate is sketch Y and the extrusion is 6 mm deep.

For radius R the centre is at height H−R. The wall contact solves
t + R x′(t)/√(1+x′(t)²) = H−R. The left side has derivative at least
0.875. The chamfer contact has straight distance R from (x(H), H)
as required by [Springcraft](../../../upstream/doc/api.md#chamfer).
With the low cap the two contacts are at −0.428224 and −0.374757 mm
respectively. With the higher cap they are at 0.570612 and 0.508661.
[Integration](check.mjs) of the retained width times depth, or π times
the squared radius, agrees with the [six Quiddity 0.7.3 volumes](measurements.csv)
within 1e-8 mm³. This is a diagnostic comparison only.

## Ten archived declines

The [rim calculation](rims.mjs) checks each of seven point selectors
across five convex [turned rings](../../../upstream/suite/src/generate/splines.rs#L613-L677).
It evaluates the original uniform cubic and its inward normal.
The [vertical calculation](vertical.mjs) checks five more selections
on [intersecting prisms](../../../upstream/suite/src/generate/splines.rs#L923-L975).
It solves for the intersection of inward offsets for the fillets
and the straight setback on each wall for chamfers.

| Boundary | Edge parameter | Join | Fillet contact | Chamfer contact |
|---|---:|---:|---:|---:|
| Turned outer | 8.047072 | 8 | 7.708850 | 7.866971 |
| Turned inner | 4.952928 | 5 | 5.291150 | 5.133029 |
| Vertical wall crossing a join | 7.944354 | 8 | 8.004390 | 8.048138 |

These calculations use zero-based span coordinates. At a C² knot
the jump in the arc-length derivative of signed curvature is
det(C′, ΔC‴)/|C′|⁴. For unit knots ΔC‴ is the fourth forward difference
of five controls. The measured jumps from the supplied coefficients
are −0.003996319 mm⁻² on the rings and −0.000326230 mm⁻² on the prisms.
A regular single cubic has no such jump. Removing the join as in the
analytic control would change these inputs. The five turned and five
vertical declines are candidates for a compiler fix. The eight sharp
corner declines have [separate diagnostics](../sharp/README.md).

## Reproduce

From the repository root with PARTUP set and an empty OUT directory,
run the four offline checks first. The three split controls with the
lower cap currently return a diagnostic and no STEP.

~~~bash
d=pilots/fix160/joins
for check in stations check rims vertical; do node "$d/$check.mjs"; done
for source in "$d"/*.part; do
  step="$OUT/$(basename "$source").step"
  if "$PARTUP" build "$source" -o "$step"; then
    target/release/examples/inspect_export "$step"
  fi
done
~~~
