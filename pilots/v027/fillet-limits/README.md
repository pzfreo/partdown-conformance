# Fillets beyond the available space

All 32 requests require refusal under Springcraft B18. The [nine pilots](selection.ids)
sample the first, middle and last requests per family after ordering by
previous diagnostic then ID. Runs use sorted IDs. [Before](before.json)
at 68f7b890a, all nine refusals were marked unsupported on the
[pinned PartUp 0.2.7 CLI](../README.md). The [intermediate test](partial.json)
recognised the six parallel-face cases. It missed the three ball cases
because Springcraft supplies its own sphere and box alternatives to
the worker. The [repeat](repeat.json) and [other 23](remaining.json)
all pass. These are confirmations of earlier marks.

| Family | Count | Independent check |
|---|---:|---|
| fillet-over-limit | 16 | The two selected edges share a side narrower than the requested diameter. The adjacent rounds would overlap. |
| fillet-plate-past-half-thickness | 8 | Top and bottom rounds require more than the plate height. |
| fillet-hole-rims-in-a-ball-past-their-limit | 8 | The ball centre cannot reach the far end of the high X wall. |

For the [hole requests](../../../upstream/suite/src/generate/posts.rs),
the rolling ball of radius r touches the sphere of radius R internally.
Its centre lies at radius R − r, with X coordinate x + r for the wall
at x. Thus the maximum squared Y reach is (R − r)² − (x + r)².
All eight selected walls include an endpoint beyond that reach.
The [checker](check.mjs) takes r from the standalone step-01.part
because these chain records omit the feature field.

The worker requires the matching operation and exact diagnostic. For
parallel faces it checks the reported radius, bindings and gap against
the extrusion. For the holes it requires a difference between a revolution
and an extrusion and verifies the radius when supplied. The input files
and judge are unchanged. The [manifest](calls.json) matches the original
and final nine calls for each primary program, stock STEP and final
diagnostic. No failed edit emitted STEP for secondary measurement.
In the chain cases, calls 1 and 2 construct the operands. Calls 3 and 4
correspond to base.part and step-01.part.

## Reproduction

The first command checks the saved reports offline. To reproduce the
final runs set PARTUP as above and build the release binaries. For the
optional manifest comparison, also record the initial pilot under
before/ with the original worker and identical arguments.

~~~bash
set -euo pipefail
d=pilots/v027/fillet-limits
node "$d/check.mjs"
w=$(mktemp -d)
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run "$d/selection.ids" "$w/repeat" "${flags[@]}"
target/release/partdown-corpus run "$d/remaining.ids" "$w/remaining" "${flags[@]}"
node "$d/check.mjs" "$w" | cmp - "$d/calls.json"
~~~
