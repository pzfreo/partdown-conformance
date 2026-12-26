# Quiddity drawing measurements, 26 December 2026 UTC


**Update** — [Projection family review](../../results/projections.md) supersedes the projection counts below. Section and display results remain provisional.
These are provisional Partdown 2 measurements with PartUp 0.2.5 and
Quiddity 0.7.3. The primary [review](../../results/measurements.md)
retains the original unsupported marks pending review of these retests.
Use each ID once. The [initial record](initial.json) is historical.

| Request | [Pilot](pilot.json) | [Expansion](expansion.json) | Still to diagnose |
|---|---|---|---|
| Hidden lines | 3/3 | 18/27 | Nine B38 misses on cylinders and drilled boxes |
| Sections | 2/3 | Held | Sphere returned no section |
| Display | 2/3 | Held | Sphere mesh failed to converge |

These are 25 passes at 1e-7, ten failures and one refusal. No OCCT
drawing response yet. No PartUp attribution. All final build input and
output hashes matched [the stock builds](../../results/measurement-inputs.csv),
including the final Boolean call for multi-call requests.

## Replay

Use the first, middle and last sorted ID for each of the three families.
After all three projection pilots passed, run only its remaining 27 IDs.
Use a new directory for each run. The optional flag enables all three
queries at the pinned judge's 0.01 mm chord tolerance.

~~~sh
cargo build --release --locked --bins
for group in pilot expansion; do
  target/release/partdown-corpus run pilots/drawings/$group.ids target/drawing-$group --drawings --normals --closest --cylinder
done
cargo run --release --locked --example drawing_audit -- target/drawing-pilot
~~~

## Interpretation

* B38 uses the judge's view axes. Quiddity points toward the viewer,
  opposite the requested direction of sight. In the first run a drilled
  box had projected vertices 2.44e-5 mm off the expected curves. The
  worker now evaluates Quiddity's exact projected conics on the returned
  visibility intervals. For angular step h the linear interpolation error
  is at most a h²/8 for major radius a, since the second derivative has
  norm at most a. Sampling targets 0.001 mm or finer. This preserves the
  reader's intervals. Check their endpoints on the nine remaining misses.
* B35 passes through the reader's section pieces unchanged. On
  sections-ffb87920189c0f02 Quiddity reads one valid sphere of radius
  2.4119347127365156 mm. The plane distance is 2.0532072593412964 mm.
  Pythagoras gives a circle of radius 1.2656101329760203 mm and the
  circumference agrees with Springcraft. The reader returned zero pieces.
  The [audit](../../examples/drawing_audit.rs) checks this independently
  without supplying the curve to the judge.
* B42 uses Quiddity face meshes, surface normals at vertex parameters,
  edge samples, face indices and separate seams. Optional signed turns
  and split classification are unreported. For displays-0632df1ce6ed8959
  Quiddity reports a valid sphere of radius 1.3886012828787693 mm and
  13,900 triangles without convergence. The secondary meshing attempt
  for isolated faces also did not converge. The worker refused this mesh.
  Both spherical controls check area and volume against 4πr² and 4πr³/3.
