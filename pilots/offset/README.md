# Inward side offsets in Partdown 2

[Five additional inward closures](closing/README.md) passed on 16b827ee. The earlier seven cases below cover straight walls and inside corners.

The [drilling guide](https://github.com/pzfreo/partup/blob/30aa4c30c5a099101f3ab23a4dbec81b8f5b87d6/docs/guide/partdown-2/reference/drilling.md#raise-or-recess-part-of-a-side)
(Apache-2.0, accessed 26 December 2026 UTC) documents the segment index,
world point, signed distance and positive mask projection from a coordinate
plane. The [requests](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L7967-L8041)
supply the complete sketch, including Springcraft's own extrusion for a box.

For a straight wall of length L and extrusion height H, moving the wall
inward by a removes a rectangular strip of volume aLH. Its neighbours
are perpendicular. In the L profile the inside wall shortens the upper
arm's width from t to t − a and extends the adjoining shelf by a.
In both shapes a is smaller than the available thickness. The entire
strip lies within the original sketch projected along its positive
normal. Reuse that sketch unchanged. The selector must match one
unambiguous side midpoint. No new outline is needed.

The nine requests cover the inside wall, two different box sides, and
three controls each for invalid points and closing offsets. Controls
are the first, middle and last matching IDs in sorted order. Unsupported
controls earn no credit. The [first run](world-plane.json) passed the
original-stock measurements on the three targets but PartUp declined
the moved mask plane. The guide requires a coordinate plane.

The [second run](record.json) uses the stock's own coordinate system.
For each moved request the worker receives only its new extrusion and
moved point p. It writes the supplied profile and height on xy, with
each selector component expressed in Partdown as (p − origin) dotted
with the corresponding supplied frame axis. It runs offset again,
then uses Partdown STEP import to place the newly edited solid in the
requested frame. The original edit output never supplies the moved
answer. B16 checks moved volume and both orders of moments.

All seven eligible cases passed the unchanged judge at 1e-7. The
[one](../../results/pilot17/side/record.json) and
[six](../../results/round17/side/record.json) confirmation records
supersede only these IDs. The [hashes](sources.csv) cover each CLI
call, including moved stock (0003), fresh local edit (0004), placement
(0005) and STEP round trip (0006 and 0007).

Run with PartUp 0.2.5 and Quiddity 0.7.3 from the repository root.

~~~sh
cargo build --release --locked --bins
work=$(mktemp -d)
flags=(--normals --closest --screw --sweep --sweep-path --cylinder --step-input)
target/release/partdown-corpus run pilots/offset/selection.ids "$work/nine" "${flags[@]}"
for batch in pilot17 round17; do
    target/release/partdown-corpus run "results/$batch/side/selection.ids" "$work/run-$batch" "${flags[@]}"
done
bash pilots/offset/check.sh "$work/run" | cmp - pilots/offset/sources.csv
cargo test --locked --release --test results inward_side_offsets
~~~
