# Cylinder boundaries, bounds and self-Booleans

The [nine pilots](record.json) use the first, middle and last eligible
ID per family. They repeated at 1e-7 in the 18 confirmations with
[PartUp 2e65acf4](../../../results/main2e65.md#binary) and Quiddity 0.7.3.

| Family | Cases | Checks |
|---|---:|---|
| Boundary points | 5 | B41, 39 classifications per cylinder |
| Bounding boxes | 8 | B33, six coordinates for each of two cylinders and six unions |
| Self-Booleans | 5 | B24, union, intersection and difference |

Springcraft [places the primitives and generates the queries](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L8593-L8730).
The original frame determines the points. Replacing its [extrusion](../../../evidence/discovery/syntax-audit/cylinders.md)
with an axial tube preserves the point set of the solid, including its rims.

The [33 sources](sources.csv) matched the real CLI inputs. For each
self-union and self-intersection, [independent STEP measurements](measurements.csv)
agree with cylinder volume πr²h and area 2πr(h + r) to 1e-8.
Each self-difference produced the explicit final binding diagnostic
that all material was removed. The audit checks both the diagnostic
and the absence of a STEP file. No empty geometry is fabricated.

The bounds test computes extrema by projecting onto each signed world
axis. For a cylinder take the further end centre plus the disc radius
times the length of the direction projected onto the disc plane.
A torus contributes the corresponding major-circle support plus its
minor radius. A ball adds its radius. A box contributes each positive
projected edge. The support of a union is the larger operand support.
These formulas independently check all 48 measured coordinates to 1e-8.
The original judge and tolerances are unchanged.

Set PARTUP to the pinned executable and run from the repository root.

~~~bash
set -eu
cargo build --locked --release --bins
r=$(mktemp -d)
p=pilots/cylinders/bounds
bash pilots/cylinders/run.sh "$r" bounds bounds-{pilot16,round10,round16}
bash "$p/audit.sh" "$r" | cmp - "$p/sources.csv"
cargo run --locked --release --quiet --example tube_measure -- --query "$r/round10" | cmp - "$p/measurements.csv"
cargo test --locked --release --test results native_bounds_and_self_operations
~~~
