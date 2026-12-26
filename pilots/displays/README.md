# Display measurements, 26 December 2026 UTC

PartUp 0.2.5 and Quiddity 0.7.3 passed all 24 nonspherical display
requests at 1e-7. Each row covers four versions of each named shape.
Select the first, middle and last sorted ID per shape, then its remaining
ID on success. Count only the [two](../../results/pilot117/retest/record.json)
and [22](../../results/round117/retest/record.json) dedicated retest results.
The final standalone programs and STEP exports matched the
[stock hashes](../../results/measurement-inputs.csv).

| Group | Pilot observations | Follow-up |
|---|---|---|
| Plain, drilled and split boxes | [Nine passes](boxes/record.json) | [Three passes](boxes/expansion.json) |
| Cylinders, filleted boxes and cones | [Six passes and three cone refusals](round/record.json), [nine passes on replay](round/apex.json) | [Two passes](round/expansion.json), last cone passed in the dedicated retest |

The [earlier sphere pilot](../drawings/README.md) stalled in mesh
refinement. All four sphere requests remain pending. The two earlier
passes overlap the table above.

## Cone tip normals

At the apex the two surface derivatives are linearly dependent. Quiddity
can return no unique normal. The [Springcraft test](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/display.rs#L124-L151)
accepts a limiting normal along a ruling spanned by each incident triangle.
The [upstream example](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/display.rs#L464-L468)
assigns a separate display vertex at the same point for each triangle.

For a cone with semi-angle α the normal along a straight generator at
azimuth θ is proportional to (cos α cos θ, cos α sin θ, −sin α) in
the cone's frame, up to orientation. It is constant along that generator.
The [measurement adapter](../../worker/measure.rs) uses Quiddity’s
outward normal at the next corner of the triangle. Only the display
index at the tip is repeated. Triangle positions, order, winding and the
exported STEP stay unchanged. The replay flags a changed verdict as
expected. The three originally missing normals are the only changes of
mark. All four cones subsequently passed independent builds.

## Reproduction

~~~sh
cargo build --locked --release --bins
for group in pilot117 round117; do
  target/release/partdown-corpus run results/$group/retest/selection.ids target/display-$group --drawings --normals --closest --cylinder
done
~~~

Use the same command with the pilot or expansion IDs here and fresh
directories to reproduce subsets. The pre-correction record used
548fab376. B42 receives edge samples and adjacent face indices. Optional
signed turns and split flags remain unreported.
