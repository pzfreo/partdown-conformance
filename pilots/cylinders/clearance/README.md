# Recut bores, clearances and touching profiles

The [nine pilots](record.json) passed at 1e-7 and repeated in the 15
confirmations with the [pinned PartUp build](../../../results/main2e65.md#binary)
and Quiddity 0.7.3. All [120 sources](sources.csv) matched actual CLI calls.
Compared with aab3c5e75, only the 18 cylinders changed construction.
The endpoint and diameter check uses the original frames.

| Family | Pilots | Confirmed |
|---|---|---:|
| Recut bores | Partial depth, flush and through | 6 |
| Clearances | Skew rods and the smallest and largest radial gaps | 6 |
| Touching profiles | All eligible cases, one extrusion and two revolutions | 3 |

Springcraft [recuts the bore](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/partway.rs#L497)
after adding an arm. The bore was empty before the union. The material
inside the cutter therefore consists only of the arm segment. For cutter
radius r, arm half-width e and start x, integrate √(r² − y²) − x over
−e ≤ y ≤ e. With q = √(r² − e²) and θ = atan2(e,q), section area
A = eq + r²θ − 2ex and perimeter P = 2(e + q − x + rθ).
For common axial length h the volume is Ah and area is 2A + Ph.
We check both operand orders, the moved intersection and the repeat.

For the [clearance requests](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/asked.rs#L170)
the dowel is strictly smaller than its coaxial opening. The skew rod
axes are 4 mm apart with radii totalling 2.5 mm. All intersections are empty.
For the [touching profiles](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L612)
the first operand is unchanged. Offline checks cover every cylinder's
volume and area to absolute error below 1e-8. The original judge decides
the Boolean results with unchanged tolerances.

Set PARTUP to the pinned binary and run from the repository root.

~~~bash
set -eu
cargo build --locked --release --bins
r=$(mktemp -d)
groups=(clearance-{pilot,round}{28,83})
bash pilots/cylinders/run.sh "$r" clearance "${groups[@]}"
bash pilots/cylinders/audit.sh "$r" "${groups[@]}" | cmp - pilots/cylinders/clearance/sources.csv
cargo test --locked --release --test results native_cutters_preserve
~~~
