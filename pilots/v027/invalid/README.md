# Invalid input verdicts on PartUp 0.2.7

26 December 2026 UTC. On the [pinned Linux wheel](../README.md#reproduce)
PartUp reports the source line and column before certain diagnostics.
The [original nine](before.json) had eight unsupported results. Only
the zero-depth extrusion already had a matching location-aware rule.
The [worker](../../../worker/main.rs) now recognises the same exact
messages with a numeric position after the actual input filename.
The change leaves the general fallback rules untouched.

The [repeat](pilot.json) and [remaining 26](remaining.json) match all
35 earlier passes. The unchanged Springcraft judge applied B18 to each.
These are retests on a newer compiler, counted once in the existing ledger.

| Springcraft input | Pilot | Remaining | Reason for the verdict |
|---|---:|---:|---|
| [Blend sizes](../../../upstream/suite/src/generate.rs#L9808-L9837) | 3 | 9 | Nine negative sizes require refusal. Three zero sizes may be refused or leave the edge sharp. The diagnostic must name the final chamfer or fillet. |
| [Loft sections](../../../upstream/suite/src/generate.rs#L9727-L9740) | 3 | 5 | A later height falls below the preceding height. Check both the ordering and the monotonicity diagnostic. |
| [Primitive sizes](../../../upstream/suite/src/generate.rs#L9750-L9806) | 3 | 12 | Five nonpositive cylinder radii, five coincident cylinder endpoints and five zero extrusion depths. Require the error corresponding to the actual dimension. |

The pilot covers negative chamfer, zero fillet and zero chamfer,
first, middle and last lofts, and one of each executable size fault.
The other 15 invalid sizes are five each for boxes, cones and spheres.
They remain B. A replacement extrusion or revolution could reject a
different parameter and cannot test the missing direct constructor.

[Call evidence](calls.csv) binds every primary file to its actual CLI
input, the stock STEP hash when applicable, and the diagnostic without
the run directory. All 12 primary calls in the pilot match across the
two runs. The refused operations produced no STEP for a second reader.
All 35 outcomes are refusals, 32 required and three allowed. No compiler
defect follows from the harness failing to parse a diagnostic.

## Verification

Run the first two commands offline. To regenerate the corrected judge
reports set PARTUP as above. The original nine used the worker from
3ebdc2511 and the same flags with the recording directory named before.
With all three recordings under the same root, the final command verifies
the evidence against the raw compiler calls.

~~~bash
set -euo pipefail
d=pilots/v027/invalid
node "$d/check.mjs"
cargo test --locked --release --bin partup-springcraft
cargo build --locked --release --bins
w=$(mktemp -d)
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run "$d/selection.ids" "$w/pilot" "${flags[@]}"
target/release/partdown-corpus run "$d/remaining.ids" "$w/remaining" "${flags[@]}"
# With the initial worker recording also available at "$w/before"
node "$d/check.mjs" "$w" | cmp - "$d/calls.csv"
~~~
