# Second operands in blocked Boolean requests

26 December 2026 UTC. These are original Springcraft inputs in standalone
Partdown 2. They add partial source coverage only. All 145 requests retain
their original unsupported verdict and first gap. The scored worker and
Springcraft judge are unchanged.

The [constructor gate](../../upstream/suite/src/run.rs#L4619-L4625) requires
operand A itself for a direct constructor test. The [stand-in rule](../../upstream/suite/src/run.rs#L346-L358)
applies to companion primitives when a constructor is absent. The judge can
stop before it builds either operand. The diagnostics below check B alone
outside the judge. No alternative for A is supplied.

| Family of A | Boxes | Cylinders | Spheres | B also missing |
|---|---:|---:|---:|---:|
| Direct boxes, cones, spheres and tori | 24 | 24 | 0 | 0 |
| Slabs, including inside the limit | 15 | 8 | 10 | 13 |
| Two-bend sweeps | 9 | 10 | 0 | 0 |
| Spline sweeps | 14 | 10 | 0 | 0 |
| Conic profiles | 6 | 0 | 0 | 0 |
| Meshing gear pairs | 0 | 0 | 0 | 2 |
| Total | 68 | 52 | 10 | 15 |

The 15 unavailable companions are slabs or extrusions with weighted
gear flanks. All other companions use native tubes for cylinders and
[Springcraft's own profiles](../../upstream/protocol/src/model.rs#L605)
for box extrusions and sphere revolutions. Each index lists the exact
alternative, if any. No Boolean is emitted without both operands.

[All nine pilots](pilot.json) and [121 additional companions](remaining.json)
matched the analytic checks. Each file records the source and STEP hashes
and the measured volume, area and centroid. These are partial results only.

## Method

From the [candidate list](candidates.ids), group by the second primitive
in frozen order. Take the first, middle and last of each available kind
for [nine pilots](pilot.ids), then the [remaining 121](remaining.ids).
Use PartUp 0.2.8 at [57c7ebded](../fix160/README.md#reproduction).
The [shared check](../stock-measures.mjs) compares Quiddity 0.7.3 volume,
area and centroid to analytic predictions from operand B in the original
frozen report. A box has centroid at half its three dimensions. A cylinder
has centroid halfway along its axis. A sphere is centred at its frame
origin. Apply the supplied basis to the local centroid, with no change
to any input. The checks use absolute differences below 1e−7 in mm³,
mm² and each coordinate in mm. This is a diagnostic threshold only.

## Reproduction

With Node 24, run the first command from the root for the offline checks.
To repeat just the companion diagnostics with a pinned PARTUP, use fresh
directories. STEP timestamps may change hashes.

~~~bash
set -eu
d=pilots/companions
node "$d/check.mjs"
out=$(mktemp -d)
for batch in pilot remaining; do
  bash "$d/run.sh" "$batch" "$out/$batch" > "$out/$batch.json"
done
~~~
