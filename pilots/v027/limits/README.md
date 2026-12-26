# Edge limits on PartUp 0.2.7

Three complete families, three requests each. All [nine](selection.ids)
require a refusal under B18. The [initial worker](before.json) at
a01167d53 reported unsupported. The [repeat](pilot.json) passed all nine
after recognising located invalid-input diagnostics for the corresponding
edit. The circular message must also name the requested radius.
[CLI records](calls.json) match between runs, including both standalone
programs, stock STEP hash and diagnostic after removing the path. No edit
produced a STEP for secondary measurement. These confirm earlier results.

* [Elliptic chamfers](../../../upstream/suite/src/generate/rims.rs#L490).
  For (a cos t, b sin t) with a > b, the minimum radius of curvature
  is b²/a at t = 0. The requested setback exceeds it, so the inward
  offset folds.
* [All edges](../../../upstream/suite/src/generate/bodies.rs#L268).
  The ball diameter exceeds the entire width of the section. A half
  disc has height R. Two discs of radius R with centres D apart have
  intersection width 2R − D along their line of centres.
* [Circular rims](../../../upstream/suite/src/generate/rolling.rs#L929).
  Each ball radius r exceeds the cylinder radius R. The centre would
  need a negative radial distance R − r.

Run the first command offline. For a replay use the [pinned CLI](../README.md)
and release binaries. The final comparison requires the initial recording
under the same root as before/ using the initial worker and identical flags.

~~~bash
node pilots/v027/limits/check.mjs
set -euo pipefail
d=pilots/v027/limits
w=$(mktemp -d)
target/release/partdown-corpus run "$d/selection.ids" "$w/pilot" --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference
node "$d/check.mjs" "$w" | cmp - "$d/calls.json"
~~~
