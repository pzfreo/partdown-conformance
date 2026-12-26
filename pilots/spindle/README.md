# Point membership on spindle surfaces, 26 December 2026 UTC

All 17 previous misses passed the original judge at 1e-7 on PartUp 0.2.5
and Quiddity 0.7.3. Together with the previous passes this completes
37 cases across three Partdown 2 families.

| Family | Previous passes | Retested passes | Total |
|---|---:|---:|---:|
| fillet-rim-takes-the-whole-end | 3 | 6 | 9 |
| fillet-corner-radius-equals-round | 8 | 4 | 12 |
| lemons-and-apples | 9 | 7 | 16 |

## Evidence and selection

The original [fillet](../../results/pilot37/README.md) and
[half-apple](../../results/pilot66/README.md) investigations used
independent formulas and the Springcraft oracle. They retain both
readers' answers. The new [read-only replay](../../examples/spindle_points.rs)
checks the same STEP hashes and regenerates the B15 global and near
samples and the B9 intersection samples. All [110,592 replies](controls.csv)
agree with the oracle. The worker has no access to the formulas,
stock dimensions, expected membership or OCCT answers.

Select the [first, middle and last](selection.ids) sorted outstanding
ID per family, using zero-based index floor(n/2) for the middle. All
[nine pilots](record.json) passed. Add the [eight remaining IDs](expansion.ids)
and rerun the three original groups. Only these final reports count.

* [Four pilot37 IDs](../../results/pilot37/spindle/record.json)
* [Six round37 IDs](../../results/round37/spindle/record.json)
* [Seven round66 IDs](../../results/round66/spindle/record.json)

The [hash audit](check.sh) matched 81 calls on the pilot runs and 149
on the final runs. These include the four repeated apple intersections
per case verified in the B9 investigation. The secondary replay timed
out before recording those hashes. It keeps its original mark.

## Measurement

The [reader](../../worker/spindle.rs) only uses Quiddity data from one
geometrically valid solid. The torus quartic admits the reflected sheet
as well as the outer one. For example, at radial distance ρ the factors
involve both (ρ−R)² and (ρ+R)². Counting all roots can give the wrong
parity. The new measurement avoids relying on those counts.

For a convex shell the intersection of its supporting half-spaces is
the solid. In a local frame let S(x,y,a,b) be the maximum of
x cos u + y sin u over the trimmed angular interval [a,b]. This is the
radial distance when the azimuth belongs to the interval. Otherwise
take the greater endpoint value. For a cylindrical patch the largest
signed tangent-plane gap is S−r. For a quarter-round torus with major
radius R and minor radius F, it is S(S(x,y,a,b)−R,z,0,π/2)−F.
This order of maximization works because cos v is nonnegative on the
quarter. Include the oriented planar faces and take the largest gap.
The reader checks the face arrangement, rectangular curved trims,
orientation and edge samples. These sampled guards are specific to
the tested convex rounds and cannot establish general convexity.

The half-apple is nonconvex. It has one axial plane and one outer
spindle face bounded by two circular meridians joining the poles.
The recorded radii and frame give the signed tube gap
hypot(hypot(x,y)−R,z)−F. Intersect its negative side with the inward
half-space of the measured plane. Check the pole endpoints, meridians,
angular extent and orientation before using that measurement.

Keep native on-boundary replies. Return to the native classifier for
ambiguous gaps or unrecognized shells. No changes to Springcraft
sampling, tolerances, geometry or judge.

## Reproduction

Set P37, R37 and R66 to the original primary recording roots for
pilot37, round37 and round66. Run from the repository root with
the supplied CLI and a fresh output directory per selection.

~~~bash
cargo build --locked --release --bins --example spindle_points
target/release/examples/spindle_points "$P37"/session-1/* "$R37"/session-1/* "$R66"/session-1/* >target/spindle-controls.csv
cmp target/spindle-controls.csv pilots/spindle/controls.csv
target/release/partdown-corpus run pilots/spindle/selection.ids target/spindle-nine --normals
bash pilots/spindle/check.sh target/spindle-nine >target/spindle-nine.csv
for g in pilot37 round37 round66; do
  target/release/partdown-corpus run results/$g/spindle/selection.ids target/spindle-$g --normals
done
bash pilots/spindle/check.sh target/spindle-{pilot37,round37,round66} >target/spindle-final.csv
~~~
