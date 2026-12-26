# Seams, separation and cylinder ends

All [nine pilots](record.json) passed on the [2e65acf4 build](../../../results/main2e65.md#binary)
with Quiddity 0.7.3. We took the first, middle and last eligible ID
in each family. Their checks repeated in the confirmation runs.

| Family | Eligible | Passed at 1e-7 |
|---|---:|---:|
| Box past cylinder top | 6 | 6 |
| Seams and poles | 20 | 20 |
| Separated | 6 | 6 |

The [256 sources](sources.csv) match the recorded PartUp inputs.
Compared with 3b3b56218, the 38 cylinder operands now use native
two-station tubes. Each tube runs from O to O + hZ with diameter 2r.
All 16 box, five cone and five sphere operand files are unchanged.

The offline tests check area, volume and centroid for all 64 operands
in the original frames. See the [frustum and cylinder formulas](../limits/README.md)
and [box formulas](../bores/README.md). A sphere has area 4πr²,
volume 4πr³/3 and centre O. The Springcraft judge evaluates the
Boolean operations with the original tolerances.

Set PARTUP to the pinned executable and run from the repository root.

~~~bash
set -eu
cargo build --locked --release --bins
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" seams
groups=(seams-{pilot,round}{2,8,84})
bash pilots/cylinders/run.sh "$r" "${groups[@]}"
bash pilots/cylinders/audit.sh "$r" "${groups[@]}" | cmp - pilots/cylinders/seams/sources.csv
cargo test --locked --release --test results seams_and_separated_operands
~~~
