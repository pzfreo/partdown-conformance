# Drilled rims and patterns

The [nine pilots](record.json) use the original three pilot IDs from
each family. On [PartUp 2e65acf4](../../../results/main2e65.md#binary)
and Quiddity 0.7.3 the nine pilots and all 40 confirmations passed at
1e-7. The earlier inputs at 175c06d95 used Springcraft's extrusion
alternative for the cutters. The [requests](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/chains.rs#L99-L205)
supply upright cylinders with the default frame. The native tubes
preserve their axes and diameters. The [selector check](../../../tests/selectors.rs)
compares each point and size with the original request.

| Family | Cases | Rim points |
|---|---:|---:|
| Single chamfer | 10 | 10 |
| Single fillet | 10 | 10 |
| Pattern fillet | 20 | 76 |

The [176 measurements](measurements.csv) cover 96 intermediate
cylinders and the 80 standalone base and finished programs. Each
base and finished source matched its actual compiler input. The [offline
test](../../../tests/results.rs) checks areas and volumes to absolute
error below 1e-8 independently of the original judge.

## Geometry check

Each hole of radius r removes πr² from each broad face of a plate
of thickness t and adds cylindrical area 2πrt. For finish size s,
measure x radially out from the original hole. If the removed
section has area A and first moment M about x=0, the removed
volume is 2π(rA+M). The section is a triangle for a chamfer and
a square less a quarter disk for a fillet.

| Finish | A | M | New surface area |
|---|---|---|---|
| Chamfer | s²/2 | s³/6 | 2π(r+s/2)s√2 |
| Fillet | s²(1−π/4) | s³(5/6−π/4) | 2πs((r+s)π/2−s) |

For the fillet, subtract the quarter disk's moment πs³/4−s³/3 from
the square's s³/2. Integrate the arc radius r+s−s cos θ over the
quarter circle to obtain the new surface area. In both cases subtract
the displaced top annulus πs(2r+s) and the cylindrical strip 2πrs
before adding the new area. Sum over the distinct hole rims.

## Reproduction

Use Bash with PARTUP set to the pinned executable.

~~~bash
set -eu
cargo build --release --locked --bins
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" rims rims-{pilot,round}{26,36}
cargo run --release --locked --example tube_measure -- --edit "$r"/{pilot,round}{26,36}
cargo test --release --locked --test results drilled_rim_exports
cargo test --release --locked --test selectors
~~~
