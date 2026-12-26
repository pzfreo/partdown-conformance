# Spheroids and cap finishes, provisional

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
Same-export second opinions are in progress.

~~~sh
target/release/partdown-corpus run pilots/pilot90/selection.ids target/p90 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run pilots/round90/selection.ids target/r90 --normals --closest --screw --sweep --sweep-path
~~~

## Pilot reader comparison

[OCCT passed all five pilot misses at 1e-7](comparison.json).
Each of the 57 paired STEP exports matched the original bytes and
SHA-256. Each primary report failed B1 with missing mass. This is a
reproducible disagreement. The five original failures remain failures.
The expansion comparison is still separate and incomplete.
