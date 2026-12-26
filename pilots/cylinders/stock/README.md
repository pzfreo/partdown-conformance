# Cylinder stock before an unresolved offset

On 26 December 2026 UTC, [2e65acf4](../../../results/main2e65.md#binary)
and Quiddity 0.7.3 confirmed 40 [stock measurements](measurements.csv).
The [nine pilots](record.json) and [31 remaining requests](more/record.json)
all retain the original unsupported verdict. Each pilot family uses the
first, middle and last sorted historical cylinder ID. These supplemental
records preserve the distinction between a partial program and an edit.

| Family | Stocks checked | Original judge on the recheck |
|---|---:|---|
| chain-offset-after-cut | 20 | Stopped before modelling |
| offsets | 5 | Stopped before modelling |
| offset-faces | 15 | Stock built, face offset unavailable |

The standalone stock checks run separately from the judge. For a cylinder
of radius r and height h the area of each cap is S=πr² and its perimeter
is P=2πr. For the centred through bore in an x by y plate, S=xy−πr²
and P=2(x+y)+2πr. The cylinder extends a millimetre past both caps
and the bore lies strictly within the plate. In both groups volume is
Sh and area is 2S+Ph. Symmetry fixes all three centroid coordinates.

To reproduce, use the pinned executable and a fresh directory.

~~~bash
set -eu
r=$(mktemp -d)
p=pilots/cylinders/stock
cat "$p/selection.ids" "$p/more/selection.ids" | LC_ALL=C sort >"$r/all.ids"
while read -r id
do
  "$PARTUP" build "suite/cases/$id/base.part" -o "$r/$id.step"
done <"$r/all.ids"
cargo run --locked --release --example tube_measure -- --stock "$r/all.ids" suite "$r"
cargo build --locked --release --bins
for group in "$p" "$p/more"
do
  target/release/partdown-corpus run "$group/selection.ids" "$r/${group##*/}" \
    --cylinder --normals --closest --curvature --step-input --screw \
    --sweep --sweep-path --drawings --interference
done
cargo test --locked --release --test results cylinder_stock_checks
~~~
