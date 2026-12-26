# Cylinders at different scales and locations

The [nine pilots](record.json) use the first, middle and last sorted
eligible ID per family, with the [2e65acf4 executable](../../../results/main2e65.md#binary)
and Quiddity 0.7.3. All nine passed at 1e-7. The earlier programs at
562702bfe used Springcraft's cylinder extrusion alternative.

All 55 confirmations passed at 1e-7, including the nine pilot repeats.
The 27 scaled cases, 18 far from the origin and ten crossing rod cases
use 93 native cylinders and 17 unchanged cone operands. The largest
relative volume difference across the 110 operands was 2.22 × 10⁻¹¹
(rounded up). All [440 programs](sources.csv) matched the compiler inputs.

## Independent checks

Every tube must have diameter 2r and endpoints O and O + hZ, with the
original frame and height. We compare those numbers directly with the
Springcraft requests, including coordinates far from the origin. We
leave each cone revolution intact.

For the supplemental measurements divide both end radii by the height h
to give u and v. With q = u² + uv + v² the volume divided by h³ is
πq/3 and the area divided by h² is π(u² + v² + (u + v)√(1 + (u − v)²)).
The centroid lies h(u² + 2uv + 3v²)/(4q) along the axis from O. These
follow by integrating circular sections and measuring the slant height
of the frustum. Setting u = v gives the cylinder. Only the additional
mass calculations use dimensionless ratios. All source lengths, STEP
files and Springcraft checks retain their original scale.

Springcraft's [crossing rods](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/cuts.rs)
intersect. Their axes are perpendicular. The shortest distance between
the axes equals the distance between the rod midpoints. Five cases vary
this distance with equal radii. Five vary the radius difference with
coincident midpoints. Each set uses 5e-8, 1e-7, 2e-7, 1e-6 and 1e-4 mm.

## Replay

Set PARTUP to the pinned executable. Use a fresh output directory.
The nested tube/ranges folders preserve the earlier round 15 selections.

~~~bash
set -eu
cargo build --locked --release --bins
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" ranges
groups=(ranges-{pilot,round}{2,15,40})
bash pilots/cylinders/run.sh "$r" "${groups[@]}"
bash pilots/cylinders/audit.sh "$r" "${groups[@]}" | cmp - pilots/cylinders/ranges/sources.csv
cargo test --locked --release --test results native_tubes_preserve_scale
~~~
