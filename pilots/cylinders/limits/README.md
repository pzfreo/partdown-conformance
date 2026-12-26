# Native cylinders at small clearances and with cones

The [nine pilots](record.json) use the existing three pilot IDs for each
of the three families. The [confirmed selections](../../../results/releases.md)
retest every ID with two-station tubes on the [2e65acf4 build](../../../results/main2e65.md#binary)
and Quiddity 0.7.3. All 90 passed at 1e-7. This replaces previous passes
on the earlier inputs at revision 18de1577b. The earlier reports remain
in their original directories.

| Family | IDs | Direct cylinders | Other operands |
|---|---:|---:|---|
| Nearly equal coaxial cylinders | 30 | 60 | None |
| Coaxial cone and cylinder | 30 | 30 | 30 Springcraft cone revolutions |
| Near-tangent crossing cylinders | 30 | 60 | None |

The [source audit](sources.csv) compares all 720 programs with their
actual compiler inputs. The 30 standalone cone sources are unchanged.
The offline test verifies every tube endpoint and diameter against
Springcraft's original requests and checks the measured properties of
all 180 unedited operands.

For height h and base and top radii r and s, integrate the circular
section of radius r + (s − r)z/h. Write q = r² + rs + s². Volume is
πhq/3. The centroid lies h(r² + 2rs + 3s²)/(4q) along the axis.
Area including both caps is π(r² + s² + (r + s)√(h² + (s − r)²)).
Equal radii recover the cylinder. Maximum absolute errors were below
2.3e-12 mm³, 2e-15 mm per coordinate and 1e-12 mm² respectively.
These independent checks leave every judge tolerance unchanged.

Set PARTUP to the pinned binary. Run from the repository root.

~~~bash
set -eu
cargo build --release --locked --bins
p=pilots/cylinders
r=$(mktemp -d)
bash "$p/run.sh" "$r" limits
# After inspecting the nine pilot verdicts
bash "$p/run.sh" "$r" pilot13 round13 pilot15 round15
bash "$p/audit.sh" "$r" pilot13 round13 pilot15 round15 | cmp - "$p/limits/sources.csv"
cargo test --locked --release --test results direct_cylinder_pair_sources
~~~
