# Off-axis fillets and random Boolean chains

The [nine pilots](record.json) used Partdown 2, the [pinned PartUp CLI](../../../results/main2e65.md#binary)
and Quiddity 0.7.3. All passed at 1e-7. We selected a torus union,
a blind taper in a bar and a bored sphere. Each chain group includes
a union, a difference and an intersection at the root of the first
operand. The groups differ in where the cylinders occur.

| Springcraft request | Pilots | Eligible | Cylinder calls in stock or operands |
|---|---:|---:|---:|
| Off-axis fillets | 3 | 6 | 6 |
| Random chains ending with a cylinder as operand B | 3 | 11 | 16 |
| Random chains with cylinders only within operand A | 3 | 12 | 13 |

All 29 confirmation cases passed at 1e-7. These replace earlier passes.
The [off-axis expansion](../../../results/round74/tube/mixed/previous.csv)
includes one prior boundary retest and the [chain expansion](../../../results/round8/tube/mixed/previous.csv)
includes two prior compiler retests. No selection overlaps the 21 held leads.

## Independent checks

For each [off-axis pair](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/pairs.rs#L1546),
subtract the shared volume from the host volume and add the other
volume only for a union. The [offline tests](../../../tests/results.rs)
integrate the shared volume by Simpson's rule at 512 and 1,024 panels,
require agreement within 10⁻⁹ mm³ and compare the finer result to
the stock measurement within 10⁻⁸ mm³.

* For the sphere and torus use polar coordinates (s, θ) about the
  rod axis. At distance d from the host axis, d² = c² + s² + 2cs cos θ.
  For the sphere c = 4, s ≤ 3 and the half-height is √(100 − d²).
  For the torus c = 10, s ≤ 2 and the half-height is √(9 − (d − 10)²).
  Integrate twice the half-height with area element s ds dθ.
* For the frustum in the bar take horizontal slices between z = 6 and
  z = 8. Radius r = (18 − z)/3. Each slice is a disc up to the
  positive solution of r² = 64 − z². Above that height integrate
  the circular strip of half-width y = √(64 − z²) and area
  2(y√(r² − y²) + r² asin(y/r)). A sine-squared change of variable
  smooths the two ends of that interval.

The fillet witnesses and radii are unchanged from 39e574abe. The
[measurements](measurements.csv) include both the stock and the edited
STEP of each fillet. Verify the edited mass against the B14 record and
require both B15 checks. For [random chains](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L5959),
check [all eight programs](sources.csv) against actual PartUp calls.
Walk each operand in evaluation order. For every cylinder across both
families verify the diameter, axial endpoints, volume πr²h, area
2πr(r + h) and centre O + hZ/2. The judge retains responsibility
for the complete operation sequence and its tolerances.

## Reproduction

Set PARTUP to the pinned executable and run in Bash from the repository root.

~~~bash
set -euo pipefail
cargo build --locked --release --bins --example tube_measure
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" mixed mixed-{pilot74,round74,pilot8,round8}
bash pilots/cylinders/audit.sh "$r" mixed-{pilot8,round8} | cmp - pilots/cylinders/mixed/sources.csv
{
  target/release/examples/tube_measure --edit "$r"/{pilot74,round74}
  target/release/examples/tube_measure "$r"/{pilot8,round8} | tail -n +2
} | cmp - pilots/cylinders/mixed/measurements.csv
cargo test --locked --release --test results mixed_cylinders
~~~
