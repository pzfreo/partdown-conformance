# Original point-grid controls

26 December 2026 UTC. [PartUp 0.2.7](../README.md), bfd49f5ea9fd4b231e33618274abbf58b44f2207,
rejected all nine at line 3 column 10, the start of sew, with
`expected "tube"`. No STEP measurement is available. The [record](checks.csv)
pins each program. These are separate language probes with no Springcraft
score. [PartUp #115](https://github.com/pzfreo/partup/issues/115#issuecomment-8093392771)
has the public evidence for the grid form.

## Conditional mathematical predictions

Each original input gives six rings at Y from 0 to 5. Each ring has four
distinct cardinal points and a repeated seam point. This deliberately
tests a smaller ring than the [published grids](../../../evidence/discovery/dec26/phoenix/grids/README.md).
The following predictions assume the observed periodic cubic and planar
caps extend to these small examples. A different minimum grid size or
interpolation would need investigation before attributing a defect.

Each ring has equal chords. Along each column all successive increments
are equal. The measured parameter rule would give uniform knots along both
axes. In the XZ plane the first quadrant of the unit periodic cubic is
x(t) = 1 − 3t²/2 + t³/2, z(t) = 3t/2 − t³/2 for 0 ≤ t ≤ 1.
Quarter-turn copies match positions and both derivatives at every join.
Integrating 4 x(t) z′(t) gives area 61/20. The open cubic reproduces
linear motion exactly. At height y, radius is r for straight and sheared
grids or r+y for flared ones. The centre shifts in X by y only for
sheared grids. Integrate 61/20 times radius squared and its first moment
from 0 to 5 to obtain the volume and centroid in the record.

## Reproduce

From the repository root with Node 24 and PARTUP set to the executable,
run the first check offline. The second builds just these nine sources.
The runner requires the recorded diagnostic for a rejection. If a future
build succeeds, Quiddity checks validity, volume and centroid against
the predictions before reporting a match.

~~~sh
d=pilots/v027/sew-grids
node "$d/check.mjs"
cargo build --locked --release --example inspect_export
node "$d/check.mjs" "$(mktemp -d)"
~~~
