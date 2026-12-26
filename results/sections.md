# Section measurements, 26 December 2026 UTC

All 43 sections passed B35. The [trimmed-ray review](../pilots/ray-sections/README.md) added 17 passes for spheres and oblique cylinders. The [straight interval review](../pilots/straight-sections/README.md) added the final nine passes on coincident faces and axial cylinders. Together these resolved 13 earlier reader disagreements and 13 pending measurements.

## Original Quiddity HLR measurements

The Partdown 2 stock builds use PartUp 0.2.5. The unchanged Springcraft
3.1.1 B35 judge assessed Quiddity 0.7.3 on 30 IDs. Nine oblique box
cuts and eight torus cuts passed at 1e-7. OCCT 7.8.1 passed all
13 Quiddity misses on the same STEP bytes. They remain under measurement review.
The [endpoint audit](section-audit.csv) gives each plane and STEP digest.

| Group | Primary | Second opinion |
|---|---|---|
| [Two boxes and one sphere](pilot116/sections/record.json) | Two pass, sphere fail | [Sphere pass](pilot116/sections/comparison.json) |
| [Seven remaining oblique boxes](round116/sections/record.json) | Seven pass | No misses |
| [Three cuts in a face and three axial cuts](pilot120/sections/record.json) | Six fail | [Six pass](pilot120/sections/comparison.json) |
| [Eight tori and three oblique cylinders](round116/curved/record.json) | Eight pass, cylinders fail | [Three pass](round116/curved/comparison.json) |
| [Three near-crest spheres](pilot120/curved/record.json) | Three fail | [Three pass](pilot120/curved/comparison.json) |

The [original drawing pilots](../pilots/drawings/README.md) and [mirror
and section pilots](../pilots/mirror-sections/README.md) overlap these IDs.
The [curved pilots](../pilots/curved-sections/README.md) added the torus, oblique cylinder and near-crest measurements.
13 other sections still await measurement review.

## Diagnosis

[Springcraft](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L65-L103)
chains endpoints within 0.000001 mm. The 0.01 mm chord tolerance concerns
sampling along a curve. It cannot be used to close a gap. The audit
counts endpoints whose nearest other endpoint is farther than the
chaining threshold. It retains the original order and all coordinates.
Blank distance fields mean there were no points.

* sections-ffb87920189c0f02 returned zero pieces. The [sphere audit](../examples/drawing_audit.rs)
  confirms an intersection radius of 1.2656101329760203 mm from the
  exported radius and plane distance. The expected circumference is 2πr.
* sections-in-a-face-750ab42c0e05aa56 and sections-in-a-face-a80e9f9f6026bab0
  returned no pieces for a 10 × 20 face. The closed boundary has length
  60 mm. Quiddity's edge classification in hlr::section treats an on-face
  probe as outside. This is consistent with losing coplanar boundaries.
* sections-in-a-face-33a86ccb7a51d944 has two isolated ends. Its returned
  length is 60.119364 mm. At the ledge the base occupies a full 20 × 20
  square of perimeter 80 mm. The initial [OCCT check](pilot120/sections/initial/comparison.json)
  also failed. It included a 20 mm interior line where the upper wall
  meets the ledge. The [initial mark](pilot120/sections/initial/occt.json)
  is preserved.
* All three [axial cuts](pilot120/README.md) have eight isolated endpoints
  each. Maximum nearest-end gaps are 0.00004150, 0.00008628 and
  0.00009200 mm. Their points are within 6e-15 mm of the plane. The
  section of a cylinder through its axis is a rectangle of width twice
  the radius and height equal to the cylinder length, here 10 × 10 mm.

The [secondary helper](../worker/occt.cpp) asks OCCT for surface
intersection intervals restricted to each original face. It evaluates
lines and conics, with chord error bounded by the maximum radius times
the squared angular step divided by eight. For straight intervals it
checks material on both sides in the section plane. A line is internal
when both sides are occupied at both 32 and 64 times the model tolerance.
Boundary points belong to the closed solid. These probes are local to
the secondary diagnostic and may be inconclusive on thin features.
No endpoints are moved or joined. The helper creates no B-rep geometry.
The primary reader and judge are unchanged.

## Reproduce

Use fresh recording directories and the [OCCT build prerequisites](../README.md#second-opinion-on-recorded-misses).

~~~sh
cargo build --locked --release --bins
bash build-occt.sh
for group in pilot116 round116 pilot120; do
  target/release/partdown-corpus run results/$group/sections/selection.ids target/section-$group --drawings --normals --closest --cylinder
done
for group in pilot116 pilot120; do
  target/release/partdown-corpus second-opinion target/section-$group target/section-$group-occt
done
cargo run --release --locked --example section_audit -- target/section-pilot116 target/section-round116 target/section-pilot120
cargo run --release --locked --example drawing_audit -- target/section-pilot116
for group in round116 pilot120; do
  target/release/partdown-corpus run results/$group/curved/selection.ids target/curve-$group --drawings --normals --closest --cylinder
  target/release/partdown-corpus second-opinion target/curve-$group target/curve-$group-occt
done
# Additional audit rows follow the pilot and expansion order in pilots/curved-sections.
~~~
