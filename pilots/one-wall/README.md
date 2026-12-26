# One selected wall on a spherical post foot

26 December 2026 UTC. All four selected-wall setback cases passed the
original Springcraft judge at 1e-7 on [PartUp 0.2.6 main 16b827ee](../main16b8/README.md#reproduce)
with Quiddity 0.7.3. This brings the family to eight passes out of
twelve, including the [four single-radius requests](../one-radius/README.md).
Four G2 requests remain open.

## Operation and scope

[Springcraft's API](../../upstream/doc/api.md#fillet_setback) defines
the operation as a rolling fillet except where three named edges meet.
The [generator](../../upstream/suite/src/generate/posts.rs#L1698-L1725)
explicitly specifies the ordinary fillet for this one-wall case.
One selected edge cannot supply three named edges at either end.
The radius must be positive and the setback must exceed it. Both must
be finite. The translation enforces these conditions and accepts only
one point and one setback. It uses the original point with the supplied
radius, never the setback distance, in a single Partdown 2
[point-selected fillet](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/finishes.md#multiple-point-selectors)
(Apache-2.0, accessed 26 December 2026 UTC). The [standalone example](../../suite/cases/blend-post-foot-on-a-ball-by-kind-117369b91733acf8/step-01.part)
uses only the sphere and box alternatives supplied by Springcraft.

## Results

The [nine original pilot rows](record.json) cover the first, upper
middle and last sorted IDs among one-wall setbacks, three-edge
setbacks and three-edge G2 setbacks. Three one-wall edits passed. The
other six stayed unsupported. None of those controls changed marks.
The ledger uses the same three successful rows under their original
groups [pilot122](../../results/pilot122/one-wall/record.json) and
[round122](../../results/round122/one-wall/record.json), retaining
the pilot metadata. The [remaining case](../../results/pilot122/one-wall/last/record.json)
passed in a separate run.

The [selector check](../../tests/selectors.rs) verifies the exact
points and radii from seed 1. [File hashes](hashes.csv) identify the
stock, edit and exported result. The first attempt ran out of filesystem
entries during calibration, before any case ran. Only the successful
restart and its expansion contribute results.

## Reproduction

Set PARTUP to the pinned executable. Run from the repository root.

~~~bash
set -euo pipefail
d=pilots/one-wall
w=$(mktemp -d)
cargo build --locked --release --bins
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
target/release/partdown-corpus run "$d/selection.ids" "$w/nine" "${flags[@]}"
target/release/partdown-corpus run "$d/remaining.ids" "$w/last" "${flags[@]}"
bash "$d/check.sh" "$w/nine" "$w/last" | cmp - "$d/hashes.csv"
cargo test --locked --release --test selectors
~~~
