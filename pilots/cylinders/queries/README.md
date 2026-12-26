# Cylinder normals and nearest points

The [nine pilots](record.json) take the first, middle and last eligible
ID per family. They passed and repeated in the 25 confirmations on the
[pinned build](../../../results/main2e65.md#binary) with Quiddity 0.7.3.
The native tubes replace the cylinder stock or cutter from b260612e7.
The original queries remain in Springcraft. No query point is used to model the part.

| Request | Cases | Queries per case | Judge |
|---|---:|---:|---|
| Nearest point inside a through hole | 12 | 16 | B40 |
| Nearest point on a solid | 7 | 28 | B40 |
| Surface normal | 6 | 15 | B30 |

The [nearest-point requests](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L8516-L8585)
include turned stock and an off-centre hole. For a sample inside that
hole at radius ρ, its nearest point is radially outwards by r − ρ.
The sample is in the middle half of the hole, away from either rim.
The [normal cases](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L9135)
specify an axial frame. These requests do not prescribe a seam.

All [25 final sources](measurements.csv) matched the recorded PartUp calls.
The offline tests check endpoints, diameters, judge clauses and sample counts.
For a drilled square block of width w and height h, each end has area
E = w² − πr². The material volume is Eh and the surface area is
2E + (4w + 2πr)h. For an uncut cylinder the corresponding values are
πr²h and 2πr(h + r). Measured STEP volumes and areas agree within 1e-8.

Set PARTUP to the pinned executable and run from the repository root.

~~~bash
set -eu
cargo build --locked --release --bins
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" queries queries-{pilot67,round66,round67}
cargo run --locked --release --quiet --example tube_measure -- --query \
  "$r"/{pilot67,round66,round67} | cmp - pilots/cylinders/queries/measurements.csv
cargo test --locked --release --test results native_cylinder_query_exports
~~~
