# Spheroids and cap finishes

> Historical diagnosis. See the [boundary measurement retests](../../pilots/residual/README.md) for the later passes.

**Retests** — [Thirteen mass-only cases](../../pilots/pole-mass/README.md) and [nine point classification cases](../../pilots/pole-points/README.md) now pass. These families have 31 passes, two thin caps under review and three cases with insufficient language evidence. The table below records the earlier runs.

The [profile proof and controls](../../evidence/discovery/meridians/README.md)
explain the elliptical meridian and its circular special case. All
geometry stays in the sketch, original revolution and requested calls.
Each family uses the first, middle and last sorted IDs.

| Family | Pass | Fail | Unsupported |
|---|---:|---:|---:|
| Spheroids | 6 | 18 | 0 |
| Cap fillet | 2 | 4 | 0 |
| Cap chamfer | 1 | 2 | 3 |

The nine pilots had three passes, five failures and one unsupported
request. The 27 remaining cases added six passes, 19 failures and
two unsupported requests. All 210 primary files reached by the judge
matched the saved inputs. Three stock files were unreached because
the two-distance operation was unavailable. The [Partdown 3 probes](../../pilots/v3/README.md)
leave the order of the two dimensions and composition of selectors
open. Those three requests are B for now.

The 24 failed checks include 21 B1 failures with unavailable mass and
three B16 failures with missing volume after moving the shape. Preserve
the actual checks per ID. Analytic controls identify a reader discrepancy
on simpler exports. The controls alone cannot assign the 24 failures.
Both readers used the same saved STEP exports.

~~~sh
target/release/partdown-corpus run results/pilot90/selection.ids target/p90 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round90/selection.ids target/r90 --normals --closest --screw --sweep --sweep-path
~~~

## Pilot reader comparison

[OCCT passed all five pilot misses at 1e-7](comparison.json).
Each of the 57 paired STEP exports matched the original bytes and
SHA-256. Each primary report failed B1 with missing mass. This is a
reproducible disagreement. The five original failures remain failures.
The expansion results follow below.

## Expansion reader comparison

[OCCT passed 17 of the 19 remaining misses](../round90/comparison.json).
All 217 paired exports matched the original hashes and bytes. No
replay timed out. This comparison predates the timing change described
in [round 85](../pilot85/README.md). Neither report replaces the other.

The two remaining intersections are prolate caps with a = 3, c = 6
and height h = 0.000006 mm. The [original construction](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/conics.rs#L84-L109)
cuts at c − h. Integrating πa²(1 − z²/c²) over this interval gives
πa²(h²/c − h³/(3c²)), approximately 1.69645946745e−10 mm³.

* For spheroids-2046dd0e32e52398, call 0004, Quiddity returned
  1.6964594674063563e−10 mm³ for the intersection. OCCT returned no
  mass for that export. Quiddity failed elsewhere on the case.
* For spheroids-a02fa00c033cfef6 both readers measured this volume
  to within 5e−20 mm³. The marked B9 point equals the supplied origin
  plus 5.999997 times its Z direction to within 1e−15 mm per coordinate.
  It is on the axis, 0.000003 mm from either end, inside the cap.
  Quiddity passed this marked-point check. OCCT missed it. Neither
  reader's volume determines correct point classification.

All 24 primary failures remain under review. Secondary agreement with an
analytic volume on one call cannot settle every operation of a case.

## Call-level follow-up

The [mass audit](mass.md) isolates 68 failed measurements in the
24 cases. Thirteen cases have evidence of a measuring fault alone,
nine also have primary point failures and two have secondary misses.
Keep all primary verdicts until the original checks can pass.
