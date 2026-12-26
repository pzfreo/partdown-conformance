# PartUp handover for plotted spline formulas

26 December 2026 UTC. Local follow-up to [PartUp #137](https://github.com/pzfreo/partup/issues/137).
The public pair establishes a formula containing a spline of an angular
plot used in a loft sketch. PartUp 0.2.6 at
16b827ee1a7bc162c9f6db216d6eee8de505e744 rejects that nesting at parse
time. This isolates a compiler compatibility gap for the public form.
It leaves the five Springcraft revolve requests [under review](../README.md).
No local diagnostics were posted externally.

## Reproduce the parser failure

Use the [pinned executable](../../../main16b8/README.md#reproduce).
Save this original [40-station control](loft-formula40.part) as ring.part
and run `partup build ring.part -o ring.step`.

~~~text
partdown 2
part "Regular loft formula40" {
  let profile = formula(radius, is: spline(plot(a, from: 0 deg, to: 351 deg, count: 40, at: [2.4 + radius * cos(a), radius * sin(a)])))
  sketch lower on xy(0) { outline = profile(2.4897402838292817) }
  sketch upper on xy(1) { outline = profile(2.4897402838292817) }
  stock = loft([lower, upper])
}
~~~

Expected behaviour at line 3 is to accept the plot call as the spline
argument inside the formula. The angular range includes both ends and
has 40 distinct stations spaced at 9 degrees. The sketches use equal
profiles on parallel planes one millimetre apart. The CLI instead
reports `3:48: expected ")"` at the opening parenthesis of plot, then
`unsupported profile profile` at the first use. The second diagnostic
may follow from the first. No STEP exists for measurement.

The [public source](https://github.com/hawthorne-ben/eclipse-lamp/blob/d85af0fb0adfb2191dd4f822d62339ca33324eb6/cad/eclipse_rim.part.txt#L17-L55)
and [author's STEP](https://github.com/hawthorne-ben/eclipse-lamp/blob/d85af0fb0adfb2191dd4f822d62339ca33324eb6/models/step/shade.step)
are from hawthorne-ben/eclipse-lamp, MIT, commit
d85af0fb0adfb2191dd4f822d62339ca33324eb6 of 24 December 2026, accessed
26 December 2026 UTC. The [independent measurements](../../../../evidence/discovery/dec26/lamp/README.md)
support periodic centripetal interpolation at the loft ends. This
reduction retains the nesting and angular interval while replacing
the radius function by a scalar parameter and using two sections.
The published file does not establish the interior of an arbitrary
loft or the other two operations below.

## Nine diagnostic builds

| Sketch consumer | Formula, 40 points | Formula, 8 points | Named plot, 8 points |
|---|---|---|---|
| Loft | expected ")" | expected ")" | expected Ratio |
| Extrusion | expected ")" | expected ")" | expected Ratio |
| Revolution | expected ")" | expected ")" | expected Ratio |

All six formula diagnostics start at the same token. The three named
variants instead fail at the zero in `from: 0 deg`. They isolate a
separate question about angle ranges. The [path guide](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/paths.md)
(Apache-2.0, accessed 26 December 2026 UTC) illustrates a named plot
with dimensionless bounds. Neither source settles whether binding an
angular plot outside the formula must preserve its interpretation.
Keep this diagnostic provisional. See [all messages](diagnostics.txt).

## Independent checks for a future build

Under the periodic interpretation, N evenly spaced stations at radius
2.5(4+2 cos(2π/N))/6 interpolate the uniform cubic with regular control
polygon of radius 2.5, by the [knot identity](../README.md). Integrate
(x y′ − y x′)/2 over each cubic span. The [offline check](check.mjs)
uses three Gauss nodes, exact through degree five. Rotational symmetry
places the centroid at (2.4,0).

| Stations | Section area in mm² | Least x in mm | Quarter turn |
|---|---:|---:|---|
| 8 | 15.968629734159 | 0.144077682345 | 60.200315832876 mm³ by Pappus |
| 40 | 19.474092402637 | −0.089740283829 | Axis crosses the interior |

The 40-point turn is a crossing control. A parsing failure cannot count
as a geometric refusal. For each unit extrusion the numerical volume
in mm³ should equal the section area in mm². Check the loft ends
individually. These are prospective diagnostic values only.

## Replay from repository root

~~~bash
set -euo pipefail
d=pilots/axis/rings/formula
node "$d/check.mjs"
w=$(mktemp -d)
for f in "$d"/*.part; do
    p="$w/$(basename "$f" .part).step"
    if "$PARTUP" build "$f" -o "$p" >>"$w/log" 2>&1; then exit 1; fi
    test ! -e "$p"
done
cmp "$w/log" "$d/diagnostics.txt"
~~~

## PartUp 0.2.7 confirmation

26 December 2026 UTC. On the [pinned 0.2.7 CLI](../../../v027/README.md),
the replay above returned exit status 1 for all nine files. No STEP
was emitted. The combined log matched diagnostics.txt byte for byte
(SHA-256 3778e14cc1ccbaa85d569912197012c532a38c9fbca365c1c9e79f22a939e426).
The independent area check also passed. The five candidate requests
remain B. These are local syntax controls with no Springcraft marks.
