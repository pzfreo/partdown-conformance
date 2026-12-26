# Partdown 2 closed plotted splines, 26 December 2026 UTC

The two end boundaries of a published loft agree with periodic cubic
interpolation using centripetal spacing. This helps distinguish three
plausible interpretations of plotted points. It leaves all 152 Springcraft
periodic control spline requests open. [PartUp #137](https://github.com/pzfreo/partup/issues/137)
records the observation for compiler work. No PartUp behaviour was tested here.

## Public pair

Hawthorne-ben/eclipse-lamp, [MIT](https://github.com/hawthorne-ben/eclipse-lamp/blob/d85af0fb0adfb2191dd4f822d62339ca33324eb6/LICENSE),
commit d85af0fb0adfb2191dd4f822d62339ca33324eb6, 24 December 2026,
accessed 26 December 2026 UTC. The [source](https://github.com/hawthorne-ben/eclipse-lamp/blob/d85af0fb0adfb2191dd4f822d62339ca33324eb6/cad/eclipse_rim.part.txt#L17-L55)
and [publisher's STEP](https://github.com/hawthorne-ben/eclipse-lamp/blob/d85af0fb0adfb2191dd4f822d62339ca33324eb6/models/step/shade.step)
have different filenames. Both identify the Corona rim. Using the source
defaults gives all 80 observed stations within 3e-14 mm. The 16-profile
loft uses spline(plot(...)) with 40 stations per profile from 0 through
351 degrees in steps of 9 degrees, omitting a repeated start.

The [read-only check](check.mjs) pins both files by SHA-256. It examines
STEP curves 43216 and 43261 at z = 0 and 43127 and 43300 at z = 32 mm.
The cubic knot multiplicities are four at each end and three internally,
so each knot interval gives a cubic Bézier segment. Each loop has 42 such
segments. Two station intervals are split, after indices 13 and 26.

For stations P indexed cyclically, set hᵢ = |Pᵢ₊₁ − Pᵢ|^α. With
a = hᵢ₋₁ and b = hᵢ, continuity of second derivatives gives

    b Mᵢ₋₁ + 2(a+b) Mᵢ + a Mᵢ₊₁ = 3[(b/a)(Pᵢ−Pᵢ₋₁) + (a/b)(Pᵢ₊₁−Pᵢ)].

Solve for derivatives M by 70 Jacobi iterations (contraction factor ½).
Predict the inner controls Pᵢ + b Mᵢ/3 and Pᵢ₊₁ − b Mᵢ₊₁/3.
Each row compares 76 controls in 38 intact intervals without fitting
any parameters to the STEP. Values are maximum distances in mm.

| z (mm) | Uniform α=0 | Centripetal α=½ | Chord length α=1 |
|---:|---:|---:|---:|
| 0 | 0.033642 | 2.31e-14 | 0.033008 |
| 32 | 0.136836 | 4.36e-14 | 0.137657 |

For each split interval, fit one split fraction using the first handle
length ratio. De Casteljau subdivision then agrees within 2.25e-14 mm.
These four additional comparisons depend on fitted fractions. See
[measurements](measurements.json). This observation is limited to the two
closed end profiles. Open paths, explicit control lists, repeated ends,
intermediate sections and implementation details remain untested.

## Why the requests stay open

The [Springcraft API](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#L160-L171)
specifies controls, knots and degree. The [request audit](requests.mjs)
reads records for the first gap named periodic control spline in the
[ledger](../../../../results/cases.csv). [Per-ID bounds](requests.csv)
count occurrences including repeats in each archived record.

| Degree | IDs | Occurrences |
|---:|---:|---:|
| 1 | 6 | 6 |
| 2 | 3 | 3 |
| 3 | 141 | 364 |
| 5 | 2 | 4 |

Every cubic has uniform knots and at least four cyclic indices before
the first three controls repeat. On each span the four basis weights
are nonnegative, sum to one and each is at most 4/6. Project the controls
onto a unit direction. If the largest projection M exceeds the runner-up
L, the curve's projection is at most (2M+L)/3. The extreme control is
therefore at least (M−L)/3 from the curve. Take the strongest bound among
six directions per spline, then the weakest across splines per ID.

The minimum bound across all 364 cubic occurrences is 0.0888938 mm
(rounded). Directly interpolating the controls would pass through a point
outside the requested curve in every cubic case. The other 11 requests
use degrees for which this example gives no rule. This rules out one
translation shortcut and leaves the search for faithful expressions open.

## Search scope

[Source register](screen.csv) records links, commits, Git blob IDs,
licences and access dates for 250 design paths in ten public repositories.
Counting once per distinct blob gives the following lexical screen of
calls after excluding strings and line comments.

| Version | Files | spline | offset | cut | grid | shell | union/difference including _all |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2 | 117 | 11 | 1 | 193 | 7 | 0 | 0 |
| 3 | 96 | 0 | 0 | 154 | 10 | 3 | 0 |

The only [offset](https://github.com/shibuta008-tech/stopwatch-goggles/blob/c2d3e8ec282c53e772a0929c1e908fa3fef52731/model/partdown/frame.part.txt#L27)
operates inside a sketch. It does not establish a parallel body for the
149 solid offsets. No cut call showed multiple positional solid tools.
The 21 union_all and 33 difference_all requests compare a batch operation
with successive binary operations. Repeating the same binary sequence
on both sides would discard that distinction. These are sample findings,
with no inference of language-wide absence.

## Reproduce from the repository root

Used Node 24.22.3. Other math libraries may differ in the last digits.
The numeric assertions concern this public pair alone.

```sh
set -eu
d=evidence/discovery/dec26/lamp
r=$(mktemp -d)
base=https://raw.githubusercontent.com/hawthorne-ben/eclipse-lamp/d85af0fb0adfb2191dd4f822d62339ca33324eb6
curl -fsSL "$base/cad/eclipse_rim.part.txt" -o "$r/rim.txt"
curl -fsSL "$base/models/step/shade.step" -o "$r/shade.step"
node "$d/check.mjs" "$r/rim.txt" "$r/shade.step" | cmp - "$d/measurements.json"
node "$d/requests.mjs" | cmp - "$d/requests.csv"
```
