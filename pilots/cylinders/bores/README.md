# Box and cylinder operands

The [nine pilots](record.json) use the first, middle and last sorted
eligible IDs in each family. The [confirmation records](../../../results/releases.md)
include all 20 flush bores, all 12 holes near breaking through, and
the 18 thin solids with cylinders. The other 12 thin solids pair two
boxes and retain their earlier results. All 50 passed at 1e-7 with
the [2e65acf4 executable](../../../results/main2e65.md#binary) and Quiddity
0.7.3. The previous programs at 6c3cbfd6d used Springcraft's cylinder
alternative. Each box source is unchanged.

The [400 source hashes](sources.csv) cover the two operands and six
combined programs per ID. We compared each with its recorded CLI input.
The checks use the supplied cylinder endpoints O and O + hZ, diameter
2r and centre O + hZ/2. Volume is πr²h and area is 2πr(r+h). For box
sides a, b and c the centre is halfway along each local dimension,
volume is abc and area is 2(ab + bc + ca). The offline tests check both
operands in their original frames and compare the nine pilot checks
with their repeats. The Springcraft judge decides each Boolean result.

Set PARTUP to the pinned binary. Run from the repository root.

~~~bash
set -eu
cargo build --release --locked --bins
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" bores
groups=(pilot12 round12 pilot21 round21 pilot39 round39)
bash pilots/cylinders/run.sh "$r" "${groups[@]}"
bash pilots/cylinders/audit.sh "$r" "${groups[@]}" | cmp - pilots/cylinders/bores/sources.csv
cargo test --locked --release --test results bore_sources_and_operand_properties
~~~
