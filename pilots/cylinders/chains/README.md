# Direct cylinders in Boolean chains

The first, middle and last eligible IDs in each family made up the
[nine pilots](record.json). All 46 requests, including the nine pilots,
passed the original 1e-7 checks on [2e65acf4](../../../results/main2e65.md#binary)
with Quiddity 0.7.3. These replace historical passes using Springcraft's
cylinder extrusion at revision 97a8fede7. No score increase follows.

| Family | Cases | Cylinder calls in the two original operands |
|---|---:|---:|
| Drilled plates | 20 | 89 |
| Long chains | 20 | 138 |
| Many holes | 6 | 348 |

The [source audit](sources.csv) compares all 368 standalone programs to
the matching PartUp calls. Each chain is evaluated in its original order.
A primitive requires one build. Each Boolean requires both subtrees
followed by a build of the combined program. Moved operands have fresh
calls. The final intersection uses both moved operands.

The [575 isolated tube measurements](measurements.csv) retain the
standalone call numbers and input and output hashes. The [reader](../../../examples/tube_measure.rs)
walks the two original operands in evaluation order and checks the
endpoints O and O+hZ and diameter 2r of each intermediate cylinder.
The offline test checks its measured volume πr²h, area 2πr(r+h)
and centroid O+hZ/2 to absolute error below 1e-8. These checks supplement
the original Boolean judge. They never replace its marks.

To reproduce with PARTUP pointing to the pinned executable, use Bash
from the repository root. The recordings use over 20,000 directory
entries. Each batch can also be run and archived separately.

~~~bash
set -eu
cargo build --locked --release --bins
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" chains
groups=(chains-{pilot21,round21,pilot66,round66,pilot84,round84})
bash pilots/cylinders/run.sh "$r" "${groups[@]}"
bash pilots/cylinders/audit.sh "$r" "${groups[@]}" | cmp - pilots/cylinders/chains/sources.csv
cargo run --locked --release --example tube_measure -- "$r"/{pilot21,round21,pilot66,round66,pilot84,round84}
cargo test --locked --release --test results native_cylinder_chains
~~~
