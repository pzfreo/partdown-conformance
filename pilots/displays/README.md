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

## Sphere displays

All four sphere requests passed in the [first batch](../../results/pilot117/spheres/record.json)
and [second batch](../../results/round117/spheres/record.json) combined.
Together with the 24 above, all 28 displays pass. The [nine pilots](spheres/record.json)
cover the first, middle and last sorted IDs for spheres, cylinders and
cones. The latter two groups provide regression controls. The dedicated
retests repeated the three spheres and added displays-4d3282c90adee5ff.
Only the dedicated results count.

The [earlier sphere pilot](../drawings/README.md) stalled in refinement.
The worker now checks isolated faces for convergence, sampled deviation
within the original 0.01 mm and outward triangle orientation. For vertices
a, b and c in mesh order, (b − a) × (c − a) must have positive dot product
with the STEP surface normal at each corner. A failed check discards the
whole mesh. Quiddity can retry at half and then quarter chord error while
keeping the angular setting at 0.15 rad. The adapter passes the first
qualifying mesh through unchanged. It never moves vertices, flips triangles
or consults a judge result to choose a mesh.

* displays-0632df1ce6ed8959 converged at 0.005 mm after an unconverged
  13,900-triangle mesh at 0.01 mm.
* displays-7cabe616b1cf4f43 passed the [initial judge run](spheres/initial.json),
  but Quiddity sampled a deviation of 0.0102275 mm. At 0.005 mm the
  deviation fell to 0.0050862 mm while [B42 found six opposing vertex
  normals](spheres/deflection.json). At 0.0025 mm all 58,720 triangles
  agreed with their normals and the sampled maximum was 0.0024992 mm.
* The two remaining spheres passed all checks at the first setting.

The [mesh audit](spheres/meshes.csv) records every attempt on the final
STEP exports. Sampled maxima are diagnostics. They do not bound the global error.
The original judge independently scores all B42 checks.

~~~sh
cargo build --release --locked --bins --example sphere_mesh_audit
target/release/partdown-corpus run pilots/displays/spheres/selection.ids target/nine-displays --drawings --normals --closest --cylinder
for g in pilot117 round117; do
  target/release/partdown-corpus run results/$g/spheres/selection.ids target/check-$g --drawings --normals --closest --cylinder
done
target/release/examples/sphere_mesh_audit target/check-pilot117 target/check-round117 >target/meshes.csv
cmp pilots/displays/spheres/meshes.csv target/meshes.csv
~~~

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
