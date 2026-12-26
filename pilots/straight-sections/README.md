# Coincident and axial section measurements

On 26 December 2026 UTC the [nine remaining sections](record.json)
passed [B35](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3125-L3199)
at 1e-7 on PartUp 0.2.5 with Quiddity 0.7.3. These nine comprise all
six coincident-face cuts and all three axial cuts. The [six repeats](../../results/pilot120/straight/record.json)
and [three repeats](../../results/round120/straight/record.json) count
once. They reproduced every [measured interval](intervals.json) exactly.
The [earlier HLR misses](../../results/pilot120/sections/record.json)
and [paired OCCT comparison](../../results/pilot120/sections/comparison.json)
remain available.

## Independent controls

The [Springcraft generator](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/asked.rs#L50-L113)
specifies these dimensions before rigid placement. Rigid motion preserves
length and area. The [regression test](../../tests/results.rs) applies
Springcraft's endpoint chaining to the archived pieces. It checks one
closed outline, sums the interval lengths and measures area by half the
norm of the sum of successive cross products relative to the first point.

| Plane | IDs | Dimensions (mm) | Perimeter (mm) | Area (mm²) |
|---|---:|---|---:|---:|
| Top or bottom of box | 4 | 10 × 20 | 60 | 200 |
| Ledge of stepped prism | 2 | 20 × 20 | 80 | 400 |
| Through cylinder axis | 3 | Diameter 10 × height 10 | 40 | 100 |

## Reading the exported boundary

The [worker](../../worker/linear_sections.rs) has only the exported
STEP and the section plane. It handles straight edges and whole
circular rims cut through their centres. It samples Quiddity's edge
curves at endpoints and locates changes in signed plane distance by
bisection. Eight initial sectors separate the two roots on a circle.
Only points evaluated on the exported edges enter the response.

On each transverse planar face, crossings lie along the intersection
direction of the two planes. On an axial cylinder cut the two straight
generators are parallel to the cylinder axis. Sorting the measurements
along each line gives consecutive intervals. A seam on a generator
does not add a second interval. Quiddity must classify the midpoint on
the boundary. Of two nearby probes across the interval in the cutting
plane, exactly one must lie inside or on the closed solid. This includes
the exposed ledge while excluding the internal line below the upper wall.

The side probes are at most 0.0001 mm away. The smallest distinct step
in this set is 5 mm. This local test has not been validated for thin
walls near the probe distance or arbitrary curved trims. Unsupported
configurations fall back to the original section reader. The archived
intervals confirm all nine used the straight measurement.

## Reproduction

Use fresh directories with the pinned tools and PARTUP configured.

~~~sh
cargo build --release --locked --bins --example radial_audit
target/release/partdown-corpus run pilots/straight-sections/selection.ids target/check-nine --drawings --normals --closest --cylinder
for g in pilot120 round120; do
  target/release/partdown-corpus run results/$g/straight/selection.ids target/check-straight-$g --drawings --normals --closest --cylinder
done
target/release/examples/radial_audit --straight target/check-nine >target/nine.json
target/release/examples/radial_audit --straight target/check-straight-* >target/repeat.json
cmp pilots/straight-sections/intervals.json target/nine.json
cmp target/nine.json target/repeat.json
cargo test --release --locked --test results straight_sections_measure
~~~

The audit also checks the original [source and STEP hashes](../../results/measurement-inputs.csv).
