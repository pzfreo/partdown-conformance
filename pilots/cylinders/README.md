# Direct cylinder pairs

The [documented two-station tube](../../evidence/discovery/syntax-audit/cylinders.md)
takes the original base, the endpoint O + hZ and diameter 2r.
The [nine pilots](record.json) repeat the original three pilot IDs from
each of the coaxial, crossing and parallel cylinder families. The
[confirmation runs](../../results/releases.md) use the original
Springcraft judge at 1e-7 and the [2e65acf4 binary](../../results/main2e65.md#binary).
They include normals, closest points, curvature and STEP round trips.

The prior programs at revision f5686e902 used Springcraft's
cylinder-to-extrusion alternative. The primary checks require that
the requests in those records and the current records agree on both
operands, family and test. The [source audit](sources.csv) compares
each checked-in file to the corresponding CLI input, including the
reversed operations and the transformed intersection.

To reproduce in a fresh directory, set PARTUP to the verified binary.

~~~bash
set -eu
cargo build --release --locked --bins
p=pilots/cylinders
r=$(mktemp -d)
bash "$p/run.sh" "$r" nine
# After checking the nine pilot verdicts
bash "$p/run.sh" "$r" pilot3 round3 pilot4 round4 pilot9 round9
bash "$p/audit.sh" "$r" | cmp - "$p/sources.csv"
cargo test --locked --release --test results direct_cylinder_pair_sources
~~~

The offline test compares each Quiddity volume with πr²h, area with
2πr(r + h) and centroid with O + hZ/2. These checks concern the
two unedited operands. Springcraft judges the actual Boolean results.
