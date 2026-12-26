# Curved refusals and final controls on PartUp 0.2.7

[Springcraft B18](../../../upstream/suite/src/run.rs#L3830-L3846)
confirmed 22 required refusals and two permitted ones. These are
retests of existing passes. No refused operation exported STEP for a
secondary reading. Stock builds still went through Quiddity.

## Nine pilots and five remaining executable cases

The [selection](selection.ids) takes the first, middle and last sorted
executable ID per family. Six passed in the [first run](pilot.json) at
738a4e3d8. Three sweep errors with a source position were marked
unsupported. The worker now accepts the exact axis-crossing diagnostic
for a centred circular section whose radius exceeds a positive bend
radius with nonzero angle. All nine passed in the [repeat](repeat.json),
then all [five remaining](remaining.json) passed.

| Family | Confirmed | Still B | Independent check |
|---|---:|---:|---|
| dips-past-axis | 4 | 4 | The profile has a positive X vertex and reaches negative X at a conic endpoint or at angle π inside the arc. |
| self-crossing-curved-profiles | 6 | 12 | Three profiles retrace part of a circle at angle π. Three have a second intersection between a line and the upper semicircle. |
| sweeps-past-a-bend | 4 | 0 | The section extends 0.005 mm beyond the centre of a 5 mm bend, so the inner side folds through the bend axis. |

For the semicircle, parameterise the line from its known intersection
B by B + tD. Substituting in the circle equation with centre C gives a
second root t = −2(B − C)·D / (D·D). The checker verifies 0 < t < 1,
the upper half, and the reported crossing coordinates at the CLI's
six decimal places. That display check has no role in scoring.
The 16 partial or missing translations remain outside these runs.

## Final controls

The [controls](controls.ids) cover all eight shell-past-its-limit
requests and [two single-case STEP families](fixtures.ids). In the
[first recording](controls.json), the shell refusals passed. The top
face opens and the wall thickness exceeds min(width/2, depth/2, height).
The two STEP imports were marked unsupported because the reader errors
included source locations. The worker now recognises only the specific
missing child and exterior void diagnostic forms on import and reports
a failed operation. Springcraft decides whether a refusal is permitted.
The [repeat](confirmed.json) passed all ten. The STEP files match
Springcraft byte for byte. See [missing component](../../../upstream/suite/src/generate/files.rs#L338)
and [external void](../../../upstream/suite/src/generate/files.rs#L585).

## Verification

The offline checker compares the recorded marks, inputs, stock hashes
and diagnostics. For a new run use the [pinned CLI](../README.md)
and release binaries. The last command also requires the initial
pilot and controls recordings in the same root. The initial controls
used the sweep fix before the two import diagnostics were recognised.

~~~bash
set -euo pipefail
d=pilots/v027/curved-refusals
node "$d/check.mjs"
w=$(mktemp -d)
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run "$d/selection.ids" "$w/repeat" "${flags[@]}"
target/release/partdown-corpus run "$d/remaining.ids" "$w/remaining" "${flags[@]}"
target/release/partdown-corpus run "$d/controls.ids" "$w/confirmed" "${flags[@]}"
node "$d/check.mjs" "$w" | cmp - "$d/calls.json"
~~~
